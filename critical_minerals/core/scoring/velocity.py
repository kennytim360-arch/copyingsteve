"""Tier 3: Velocity scoring engine (0-30 points, confidence: 0.6)."""

from datetime import datetime
from typing import Dict, List, Any
import yaml
from pathlib import Path
import logging

logger = logging.getLogger(__name__)


def load_config() -> Dict:
    """Load configuration from config.yaml."""
    config_path = Path(__file__).parent.parent.parent / 'config' / 'config.yaml'
    with open(config_path, 'r') as f:
        return yaml.safe_load(f)


def calculate_velocity_score(ticker: str, db) -> Dict[str, Any]:
    """
    Calculate velocity score for a ticker (Tier 3: 0-30 points).

    Scoring breakdown:
    - FAST-41 active pipeline: +10 points
    - Chinese forced divestment (ASX only): +10 points
    - Operational by 2026-12-31: +10 points
    - Operational by 2027-12-31: +5 points
    - ASX feedstock supplier: +10 points

    Max: 30 points

    Args:
        ticker: Stock ticker symbol
        db: Database instance with connection

    Returns:
        Dictionary with score, breakdown, and source quotes
    """
    config = load_config()
    velocity_config = config['scoring']['velocity']
    asx_tickers = config['asx_tickers']
    asx_feedstock_list = config['ticker_universe']['asx_feedstock']

    score = 0
    breakdown = {}
    source_quotes = []

    # Get velocity events from database
    velocity_events = db.get_velocity_events(ticker)

    # FAST-41 active pipeline
    fast41_score = 0
    for event in velocity_events:
        if event['event_type'] == 'fast41_active':
            fast41_score = velocity_config['fast41_active_pipeline']
            source_quotes.append(f"FAST-41 active pipeline ({event['event_date']})")
            break

    score += fast41_score
    breakdown['fast41_active'] = fast41_score

    # Chinese forced divestment (ASX only)
    divestment_score = 0
    if ticker in asx_tickers:
        for event in velocity_events:
            if event['event_type'] == 'chinese_divestment':
                divestment_score = velocity_config['chinese_forced_divestment']
                source_quotes.append(
                    f"Chinese forced divestment ({event['event_date']})"
                )
                break

    score += divestment_score
    breakdown['chinese_divestment'] = divestment_score

    # Operational date
    operational_score = 0
    operational_date = get_operational_date(ticker, db)

    if operational_date:
        date_2026 = datetime.strptime("2026-12-31", "%Y-%m-%d")
        date_2027 = datetime.strptime("2027-12-31", "%Y-%m-%d")
        op_date = datetime.strptime(operational_date, "%Y-%m-%d")

        if op_date <= date_2026:
            operational_score = velocity_config['operational_2026']
            source_quotes.append(f"Operational by 2026 (target: {operational_date})")
        elif op_date <= date_2027:
            operational_score = velocity_config['operational_2027']
            source_quotes.append(f"Operational by 2027 (target: {operational_date})")

    score += operational_score
    breakdown['operational'] = operational_score

    # ASX feedstock bonus
    asx_feedstock_score = 0
    if ticker in asx_feedstock_list:
        asx_feedstock_score = velocity_config['asx_feedstock_bonus']
        source_quotes.append("ASX feedstock supplier (interim US supply)")

    score += asx_feedstock_score
    breakdown['asx_feedstock'] = asx_feedstock_score

    # Cap at 30 points
    final_score = min(score, 30)
    breakdown['total'] = final_score

    # Note: Confidence is 0.6 for velocity signals (manual review may be needed)
    return {
        'score': final_score,
        'breakdown': breakdown,
        'source_quotes': source_quotes,
        'confidence': 0.6
    }


def fast41_active_pipeline(ticker: str, db) -> bool:
    """Check if ticker has active FAST-41 pipeline."""
    events = db.get_velocity_events(ticker)
    return any(e['event_type'] == 'fast41_active' for e in events)


def chinese_forced_divestment(ticker: str, db) -> bool:
    """Check if Chinese forced divestment occurred (ASX only)."""
    events = db.get_velocity_events(ticker)
    return any(e['event_type'] == 'chinese_divestment' for e in events)


def get_operational_date(ticker: str, db) -> str:
    """Get operational date for ticker's project."""
    events = db.get_velocity_events(ticker)
    for event in events:
        if event['event_type'] == 'operational_date':
            return event.get('event_value', '')
    return ''


def is_asx_feedstock(ticker: str) -> bool:
    """Check if ticker is in ASX feedstock list."""
    config = load_config()
    asx_feedstock_list = config['ticker_universe']['asx_feedstock']
    return ticker in asx_feedstock_list
