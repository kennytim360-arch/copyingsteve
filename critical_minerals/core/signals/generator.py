"""Signal generation logic with staleness detection."""

from datetime import datetime, timedelta
from typing import Dict, List, Any, Optional
import yaml
from pathlib import Path
import logging

from core.scoring import (
    calculate_policy_score,
    calculate_institutional_score,
    calculate_velocity_score,
    calculate_bonus_score
)
from core.data.confidence import requires_manual_review

logger = logging.getLogger(__name__)


def load_config() -> Dict:
    """Load configuration from config.yaml."""
    config_path = Path(__file__).parent.parent.parent / 'config' / 'config.yaml'
    with open(config_path, 'r') as f:
        return yaml.safe_load(f)


def calculate_total_score(ticker: str, db) -> Dict[str, Any]:
    """
    Calculate total score for a ticker (0-110 points).

    Components:
    - Policy (Tier 1): 0-30 points
    - Institutional (Tier 2): 0-40 points
    - Velocity (Tier 3): 0-30 points
    - Bonuses: 0-20 points (stackable)

    Args:
        ticker: Stock ticker symbol
        db: Database instance with connection

    Returns:
        Dictionary with total score and breakdowns
    """
    # Calculate all score components
    policy = calculate_policy_score(ticker, db)
    institutional = calculate_institutional_score(ticker, db)
    velocity = calculate_velocity_score(ticker, db)
    bonuses = calculate_bonus_score(ticker, db)

    # Total score (0-110 range)
    total_score = (
        policy['score'] +
        institutional['score'] +
        velocity['score'] +
        bonuses['score']
    )

    # Combine all source quotes
    all_source_quotes = (
        policy['source_quotes'] +
        institutional['source_quotes'] +
        velocity['source_quotes'] +
        bonuses['source_quotes']
    )

    return {
        'total_score': total_score,
        'policy_score': policy['score'],
        'institutional_score': institutional['score'],
        'velocity_score': velocity['score'],
        'bonus_score': bonuses['score'],
        'policy_breakdown': policy['breakdown'],
        'institutional_breakdown': institutional['breakdown'],
        'velocity_breakdown': velocity['breakdown'],
        'bonus_breakdown': bonuses['breakdown'],
        'source_quotes': all_source_quotes,
        'confidence': {
            'policy': policy['confidence'],
            'institutional': institutional['confidence'],
            'velocity': velocity['confidence']
        }
    }


def generate_signal(ticker: str, db, previous_score: Optional[int] = None) -> Dict[str, Any]:
    """
    Generate trading signal for a ticker with staleness detection.

    Signal Tiers:
    - 90-110: ULTRA_BUY
    - 75-89: BUY_SIGNAL
    - 60-74: WATCH_SIGNAL
    - 40-59: HOLD_SIGNAL
    - 20-39: AVOID_SIGNAL
    - 0-19: STRONG_AVOID

    Special:
    - DROP >= 20 points in 7 days: EXIT_SIGNAL

    Staleness:
    - > 30 days: downgrade one tier

    Args:
        ticker: Stock ticker symbol
        db: Database instance with connection
        previous_score: Previous score for EXIT detection (optional)

    Returns:
        Dictionary with signal and metadata
    """
    config = load_config()
    thresholds = config['signal_thresholds']
    asx_tickers = config['asx_tickers']

    # Calculate current score
    score_data = calculate_total_score(ticker, db)
    score = score_data['total_score']

    # Get previous signal to check staleness
    current_signal_data = db.get_current_signal(ticker)
    generated_at = datetime.now()
    staleness_days = 0

    if current_signal_data:
        previous_generated_at = datetime.fromisoformat(current_signal_data['generated_at'])
        staleness_days = (generated_at - previous_generated_at).days

    # Apply staleness downgrade (>30 days)
    if staleness_days > 30:
        logger.warning(f"{ticker}: Signal is {staleness_days} days old, applying downgrade")
        # Downgrade one tier
        if score >= 90:
            score = 75
        elif score >= 75:
            score = 60
        elif score >= 60:
            score = 40

    # Check for EXIT signal (20+ point drop in 7 days)
    if previous_score and (previous_score - score) >= 20:
        signal_type = "EXIT_SIGNAL"
        reason = f"Score dropped {previous_score - score} points in 7 days"
        risk_flags = ["URGENT_EXIT"]
    else:
        # Determine signal tier
        if score >= thresholds['ultra_buy']:
            signal_type = "ULTRA_BUY"
            reason = "Exceptional policy, institutional, and velocity alignment"
            risk_flags = []
        elif score >= thresholds['buy_signal']:
            signal_type = "BUY_SIGNAL"
            reason = "Strong fundamentals across multiple signal tiers"
            risk_flags = []
        elif score >= thresholds['watch_signal']:
            signal_type = "WATCH_SIGNAL"
            reason = "Emerging opportunity, monitor for entry"
            risk_flags = []
        elif score >= thresholds['hold_signal']:
            signal_type = "HOLD_SIGNAL"
            reason = "Maintain existing position only"
            risk_flags = ["WEAK_FUNDAMENTALS"]
        elif score >= thresholds['avoid_signal']:
            signal_type = "AVOID_SIGNAL"
            reason = "Insufficient catalysts"
            risk_flags = ["DO_NOT_ENTER"]
        else:
            signal_type = "STRONG_AVOID"
            reason = "No meaningful catalysts"
            risk_flags = ["STRONG_AVOID"]

    # Check if manual review is needed for low-confidence velocity signals
    if requires_manual_review('velocity', score_data['confidence']['velocity']):
        risk_flags.append("MANUAL_REVIEW_REQUIRED")
        logger.info(f"{ticker}: Velocity confidence low ({score_data['confidence']['velocity']}), adding to review queue")
        # Downgrade to WATCH until reviewed
        if signal_type in ["ULTRA_BUY", "BUY_SIGNAL"]:
            signal_type = "WATCH_SIGNAL"
            reason += " | Awaiting manual verification of velocity signals"

    # Add staleness warning
    if staleness_days > 7:
        risk_flags.append(f"STALE_DATA_{staleness_days}D")
        reason += f" | Data {staleness_days} days old, re-verify"

    # ASX-specific warnings
    if ticker in asx_tickers:
        # Check ASX exit date warning (within 3 months)
        asx_exit_date = datetime.strptime(config['asx_rules']['exit_date'], '%Y-%m-%d')
        asx_warning_start = datetime.strptime(config['asx_rules']['warning_start'], '%Y-%m-%d')

        if generated_at >= asx_exit_date:
            signal_type = "EXIT_SIGNAL"
            reason = "US capacity online, ASX interim role ended"
            risk_flags = ["ASX_HARD_EXIT"]
        elif generated_at >= asx_warning_start:
            risk_flags.append("ASX_EXIT_APPROACHING")
            reason += " | ASX exit in <90 days"

    # Get execution guidance
    execution_guidance = get_execution_guidance(ticker, score)

    # Build complete signal
    signal = {
        'ticker': ticker,
        'generated_at': generated_at.isoformat(),
        'score': score,
        'signal': signal_type,
        'staleness_days': staleness_days,
        'policy_score': score_data['policy_score'],
        'institutional_score': score_data['institutional_score'],
        'velocity_score': score_data['velocity_score'],
        'bonus_score': score_data['bonus_score'],
        'reason': reason,
        'risk_flags': risk_flags,
        'source_quotes': score_data['source_quotes'],
        'execution_guidance': execution_guidance,
        'score_breakdown': {
            'policy': score_data['policy_breakdown'],
            'institutional': score_data['institutional_breakdown'],
            'velocity': score_data['velocity_breakdown'],
            'bonuses': score_data['bonus_breakdown']
        },
        'confidence': score_data['confidence']
    }

    return signal


def generate_all_signals(db) -> List[Dict[str, Any]]:
    """
    Generate signals for all tickers in the universe.

    Args:
        db: Database instance with connection

    Returns:
        List of signal dictionaries sorted by score (descending)
    """
    config = load_config()
    all_tickers = []
    for tier in config['ticker_universe'].values():
        all_tickers.extend(tier)

    signals = []

    for ticker in all_tickers:
        logger.info(f"Generating signal for {ticker}")

        try:
            # Get previous score for EXIT detection
            history = db.get_score_history(ticker, days=7)
            previous_score = history[0]['score'] if history else None

            # Generate signal
            signal = generate_signal(ticker, db, previous_score)

            # Save to database
            db.save_current_signal(ticker, signal)
            db.save_score_history(
                ticker=ticker,
                date=datetime.now().strftime('%Y-%m-%d'),
                score=signal['score'],
                signal=signal['signal'],
                policy_score=signal['policy_score'],
                institutional_score=signal['institutional_score'],
                velocity_score=signal['velocity_score'],
                bonus_score=signal['bonus_score'],
                confidence_policy=signal['confidence']['policy'],
                confidence_institutional=signal['confidence']['institutional'],
                confidence_velocity=signal['confidence']['velocity'],
                source_quotes=signal['source_quotes'],
                reason=signal['reason']
            )

            # Add to review queue if needed
            if "MANUAL_REVIEW_REQUIRED" in signal['risk_flags']:
                db.add_to_review_queue(ticker, signal)

            signals.append(signal)

        except Exception as e:
            logger.error(f"Error generating signal for {ticker}: {e}")

    # Sort by score (descending)
    signals.sort(key=lambda x: x['score'], reverse=True)

    return signals


def get_execution_guidance(ticker: str, score: int) -> str:
    """
    Get execution guidance based on average volume.

    Note: In production, this would fetch real-time volume data.
    For now, returns generic guidance.
    """
    config = load_config()
    guidance_config = config['execution_guidance']

    # TODO: Fetch actual volume data from market data API
    # For now, provide conservative guidance
    if score >= 75:
        return guidance_config['medium_volume_guidance']
    else:
        return guidance_config['low_volume_guidance']
