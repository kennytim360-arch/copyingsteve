"""Tier 1: Policy scoring engine (0-30 points, confidence: 1.0)."""

from datetime import datetime, timedelta
from typing import Dict, List, Any, Optional
import yaml
from pathlib import Path
import logging

logger = logging.getLogger(__name__)


def load_config() -> Dict:
    """Load configuration from config.yaml."""
    config_path = Path(__file__).parent.parent.parent / 'config' / 'config.yaml'
    with open(config_path, 'r') as f:
        return yaml.safe_load(f)


def calculate_policy_score(ticker: str, db) -> Dict[str, Any]:
    """
    Calculate policy score for a ticker (Tier 1: 0-30 points).

    Scoring breakdown:
    - Section 232 tariff active: +30 points
    - Section 232 investigation active: +10 points
    - DASH grant >= $50M: +30 points
    - DASH grant < $50M: +20 points
    - FAST-41 permit approved: +20 points
    - FAST-41 draft EIS: +10 points
    - USGS risk = high: +10 points
    - USGS risk = medium: +5 points
    - Trade talk within 7 days (ASX only): -20 points

    Args:
        ticker: Stock ticker symbol
        db: Database instance with connection

    Returns:
        Dictionary with score, breakdown, and source quotes
    """
    config = load_config()
    policy_config = config['scoring']['policy']
    asx_tickers = config['asx_tickers']

    score = 0
    breakdown = {}
    source_quotes = []

    # Get policy events from database
    policy_events = db.get_policy_events(ticker)

    today = datetime.now()

    # Section 232 scoring
    section_232_score = 0
    for event in policy_events:
        if event['event_type'] == 'section_232_tariff':
            section_232_score = policy_config['section_232_tariff']
            source_quotes.append(f"Section 232 tariff active ({event['event_date']})")
            break
        elif event['event_type'] == 'section_232_investigation':
            # Check if investigation is still active (180-day window)
            event_date = datetime.strptime(event['event_date'], '%Y-%m-%d')
            days_since = (today - event_date).days
            if days_since <= 180:
                section_232_score = policy_config['section_232_investigation']
                source_quotes.append(f"Section 232 investigation active ({event['event_date']})")
            else:
                logger.info(f"{ticker}: Section 232 investigation expired (>{days_since} days)")

    score += section_232_score
    breakdown['section_232'] = section_232_score

    # DASH Grant scoring
    dash_grant_score = 0
    for event in policy_events:
        if event['event_type'] == 'dash_grant':
            grant_amount = event.get('event_value', 0)
            if grant_amount >= policy_config['dash_grant_threshold']:
                dash_grant_score = policy_config['dash_grant_high']
                source_quotes.append(f"DASH grant ${grant_amount:,.0f} ({event['event_date']})")
            elif grant_amount > 0:
                dash_grant_score = policy_config['dash_grant_low']
                source_quotes.append(f"DASH grant ${grant_amount:,.0f} ({event['event_date']})")
            break

    score += dash_grant_score
    breakdown['dash_grant'] = dash_grant_score

    # FAST-41 scoring
    fast41_score = 0
    for event in policy_events:
        if event['event_type'] == 'fast41_permit':
            fast41_score = policy_config['fast41_permit_approved']
            source_quotes.append(f"FAST-41 permit approved ({event['event_date']})")
            break
        elif event['event_type'] == 'fast41_draft_eis':
            fast41_score = policy_config['fast41_draft_eis']
            source_quotes.append(f"FAST-41 draft EIS published ({event['event_date']})")

    score += fast41_score
    breakdown['fast41'] = fast41_score

    # USGS risk scoring
    usgs_risk_score = 0
    for event in policy_events:
        if event['event_type'] == 'usgs_risk_high':
            usgs_risk_score = policy_config['usgs_risk_high']
            source_quotes.append(f"USGS high supply risk ({event['event_date']})")
            break
        elif event['event_type'] == 'usgs_risk_medium':
            usgs_risk_score = policy_config['usgs_risk_medium']
            source_quotes.append(f"USGS medium supply risk ({event['event_date']})")

    score += usgs_risk_score
    breakdown['usgs_risk'] = usgs_risk_score

    # Trade talk override (ASX tickers only)
    trade_talk_penalty = 0
    if ticker in asx_tickers:
        for event in policy_events:
            if event['event_type'] == 'trade_talks':
                event_date = datetime.strptime(event['event_date'], '%Y-%m-%d')
                days_until = (event_date - today).days
                if 0 <= days_until <= 7:
                    trade_talk_penalty = policy_config['trade_talk_penalty']
                    source_quotes.append(f"US-China trade talks in {days_until} days - ASX HARD AVOID")
                    break

    score += trade_talk_penalty
    breakdown['trade_talk_penalty'] = trade_talk_penalty

    # Cap at 30 points
    final_score = min(score, 30)
    breakdown['total'] = final_score

    return {
        'score': final_score,
        'breakdown': breakdown,
        'source_quotes': source_quotes,
        'confidence': 1.0
    }


def tariff_announced(ticker: str, db) -> bool:
    """Check if Section 232 tariff is active for ticker."""
    events = db.get_policy_events(ticker)
    return any(e['event_type'] == 'section_232_tariff' for e in events)


def investigation_active(ticker: str, db) -> bool:
    """Check if Section 232 investigation is active (within 180 days)."""
    events = db.get_policy_events(ticker)
    today = datetime.now()

    for event in events:
        if event['event_type'] == 'section_232_investigation':
            event_date = datetime.strptime(event['event_date'], '%Y-%m-%d')
            days_since = (today - event_date).days
            if days_since <= 180:
                return True

    return False


def get_dash_grant(ticker: str, db) -> float:
    """Get DASH grant amount for ticker."""
    events = db.get_policy_events(ticker)
    for event in events:
        if event['event_type'] == 'dash_grant':
            return event.get('event_value', 0)
    return 0


def fast41_permit_approved(ticker: str, db) -> bool:
    """Check if FAST-41 permit is approved."""
    events = db.get_policy_events(ticker)
    return any(e['event_type'] == 'fast41_permit' for e in events)


def fast41_draft_eis(ticker: str, db) -> bool:
    """Check if FAST-41 draft EIS is published."""
    events = db.get_policy_events(ticker)
    return any(e['event_type'] == 'fast41_draft_eis' for e in events)


def get_usgs_risk(ticker: str, db) -> Optional[str]:
    """Get USGS supply risk level for ticker's minerals."""
    events = db.get_policy_events(ticker)
    for event in events:
        if event['event_type'] == 'usgs_risk_high':
            return 'high'
        elif event['event_type'] == 'usgs_risk_medium':
            return 'medium'
    return None


def days_until_trade_talk(db) -> int:
    """Get days until next US-China trade talks."""
    # This would query policy_events for trade_talks event type
    # For now, return a large number (no talks scheduled)
    return 999
