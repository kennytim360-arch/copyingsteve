"""Tier 2: Institutional scoring engine (0-40 points, confidence: 0.9)."""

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


def calculate_institutional_score(ticker: str, db) -> Dict[str, Any]:
    """
    Calculate institutional score for a ticker (Tier 2: 0-40 points).

    Scoring breakdown (returns MAX of four pathways):

    Pathway 1: Institutional Stakes
    - Stake >= 10%: 30 points (+ 10 bonus if QoQ change > 2%)
    - Stake >= 8%: 20 points (+ 10 bonus if QoQ change > 2%)
    - Stake >= 5%: 10 points (+ 10 bonus if QoQ change > 2%)
    - Can reach 40 points total

    Pathway 2: Insider Buying
    - Insider buy >= $1M: 20 points
    - Any insider buy: 10 points

    Pathway 3: Political Connection
    - Adviser on board: 20 points
    - White House meeting: 10 points

    Pathway 4: EXIM Bank LOI
    - LOI >= $500M: 30 points
    - LOI >= $100M: 20 points
    - Any LOI: 10 points

    Args:
        ticker: Stock ticker symbol
        db: Database instance with connection

    Returns:
        Dictionary with score, breakdown, and source quotes
    """
    config = load_config()
    inst_config = config['scoring']['institutional']

    source_quotes = []
    breakdown = {}

    # Pathway 1: Institutional Stakes
    stake_score = calculate_stake_score(ticker, db, inst_config, source_quotes, breakdown)

    # Pathway 2: Insider Buying
    insider_score = calculate_insider_score(ticker, db, inst_config, source_quotes, breakdown)

    # Pathway 3: Political Connections
    political_score = calculate_political_score(ticker, db, inst_config, source_quotes, breakdown)

    # Pathway 4: EXIM Bank LOI
    loi_score = calculate_loi_score(ticker, db, inst_config, source_quotes, breakdown)

    # Return MAX of all pathways
    final_score = max(stake_score, insider_score, political_score, loi_score)

    breakdown['pathway_selected'] = get_selected_pathway(
        stake_score, insider_score, political_score, loi_score
    )
    breakdown['total'] = final_score

    return {
        'score': final_score,
        'breakdown': breakdown,
        'source_quotes': source_quotes,
        'confidence': 0.9
    }


def calculate_stake_score(ticker: str, db, inst_config: Dict,
                         source_quotes: List[str], breakdown: Dict) -> int:
    """Calculate score from institutional stakes."""
    holdings = db.get_institutional_holdings(ticker)

    if not holdings:
        breakdown['stake_score'] = 0
        return 0

    # Get most recent stake
    latest_holding = holdings[0]
    stake_percent = latest_holding.get('stake_percent', 0)

    # Base stake score
    if stake_percent >= inst_config['stake_threshold_high']:
        base_stake = inst_config['stake_score_high']
    elif stake_percent >= inst_config['stake_threshold_medium']:
        base_stake = inst_config['stake_score_medium']
    elif stake_percent >= inst_config['stake_threshold_low']:
        base_stake = inst_config['stake_score_low']
    else:
        base_stake = 0

    # QoQ momentum bonus
    qoq_change = calculate_qoq_change(holdings)
    qoq_bonus = 0
    if qoq_change > inst_config['qoq_momentum_threshold']:
        qoq_bonus = inst_config['qoq_momentum_bonus']
        source_quotes.append(
            f"Institutional stake {stake_percent:.1f}% (+{qoq_change:.1f}% QoQ momentum)"
        )
    else:
        source_quotes.append(f"Institutional stake {stake_percent:.1f}%")

    if latest_holding.get('institution'):
        source_quotes.append(
            f"{latest_holding['institution']} holds {stake_percent:.1f}% ({latest_holding['filing_date']})"
        )

    total_stake_score = base_stake + qoq_bonus
    breakdown['stake_score'] = total_stake_score
    breakdown['stake_percent'] = stake_percent
    breakdown['qoq_change'] = qoq_change

    return total_stake_score


def calculate_insider_score(ticker: str, db, inst_config: Dict,
                           source_quotes: List[str], breakdown: Dict) -> int:
    """Calculate score from insider buying."""
    # Check for insider transactions in the database
    cursor = db.conn.cursor()
    cursor.execute("""
        SELECT transaction_date, insider_name, transaction_type, dollar_value
        FROM insider_transactions
        WHERE ticker = ? AND transaction_type = 'buy'
        ORDER BY transaction_date DESC
        LIMIT 5
    """, (ticker,))

    transactions = cursor.fetchall()

    if not transactions:
        breakdown['insider_score'] = 0
        return 0

    # Check for >= $1M buy
    for txn in transactions:
        dollar_value = txn[3] or 0
        if dollar_value >= inst_config['insider_buy_threshold']:
            source_quotes.append(
                f"Insider buy ${dollar_value:,.0f} by {txn[1]} ({txn[0]})"
            )
            breakdown['insider_score'] = inst_config['insider_buy_high']
            return inst_config['insider_buy_high']

    # Any insider buy
    source_quotes.append(f"Recent insider buying activity")
    breakdown['insider_score'] = inst_config['insider_buy_low']
    return inst_config['insider_buy_low']


def calculate_political_score(ticker: str, db, inst_config: Dict,
                             source_quotes: List[str], breakdown: Dict) -> int:
    """Calculate score from political connections."""
    events = db.get_policy_events(ticker)

    for event in events:
        if event['event_type'] == 'adviser_on_board':
            source_quotes.append(
                f"Political adviser on board ({event.get('source_quote', '')})"
            )
            breakdown['political_score'] = inst_config['adviser_on_board']
            return inst_config['adviser_on_board']

        elif event['event_type'] == 'white_house_meeting':
            source_quotes.append(
                f"White House meeting ({event['event_date']})"
            )
            breakdown['political_score'] = inst_config['white_house_meeting']
            return inst_config['white_house_meeting']

    breakdown['political_score'] = 0
    return 0


def calculate_loi_score(ticker: str, db, inst_config: Dict,
                       source_quotes: List[str], breakdown: Dict) -> int:
    """Calculate score from EXIM Bank LOI."""
    events = db.get_policy_events(ticker)

    for event in events:
        if event['event_type'] == 'exim_loi':
            loi_amount = event.get('event_value', 0)

            if loi_amount >= inst_config['exim_loi_high_threshold']:
                source_quotes.append(f"EXIM Bank LOI ${loi_amount:,.0f} ({event['event_date']})")
                breakdown['loi_score'] = inst_config['exim_loi_high']
                return inst_config['exim_loi_high']

            elif loi_amount >= inst_config['exim_loi_medium_threshold']:
                source_quotes.append(f"EXIM Bank LOI ${loi_amount:,.0f} ({event['event_date']})")
                breakdown['loi_score'] = inst_config['exim_loi_medium']
                return inst_config['exim_loi_medium']

            elif loi_amount > 0:
                source_quotes.append(f"EXIM Bank LOI ${loi_amount:,.0f} ({event['event_date']})")
                breakdown['loi_score'] = inst_config['exim_loi_low']
                return inst_config['exim_loi_low']

    breakdown['loi_score'] = 0
    return 0


def calculate_qoq_change(holdings: List[Dict]) -> float:
    """Calculate quarter-over-quarter change in institutional holdings."""
    if len(holdings) < 2:
        return 0.0

    current = holdings[0].get('stake_percent', 0)
    previous = holdings[1].get('stake_percent', 0)

    if previous == 0:
        return 0.0

    return current - previous


def get_selected_pathway(stake: int, insider: int, political: int, loi: int) -> str:
    """Determine which scoring pathway was selected (max)."""
    scores = {
        'stake': stake,
        'insider': insider,
        'political': political,
        'loi': loi
    }

    return max(scores, key=scores.get)


def get_institutional_stake(ticker: str, db) -> float:
    """Get current institutional stake percentage."""
    holdings = db.get_institutional_holdings(ticker)
    if holdings:
        return holdings[0].get('stake_percent', 0)
    return 0


def get_qoq_change(ticker: str, db) -> float:
    """Get quarter-over-quarter change in institutional stake."""
    holdings = db.get_institutional_holdings(ticker)
    return calculate_qoq_change(holdings)


def insider_buy_geq_1m(ticker: str, db) -> bool:
    """Check if there's an insider buy >= $1M."""
    cursor = db.conn.cursor()
    cursor.execute("""
        SELECT COUNT(*) FROM insider_transactions
        WHERE ticker = ? AND transaction_type = 'buy' AND dollar_value >= 1000000
    """, (ticker,))
    count = cursor.fetchone()[0]
    return count > 0


def any_insider_buy(ticker: str, db) -> bool:
    """Check if there's any insider buying."""
    cursor = db.conn.cursor()
    cursor.execute("""
        SELECT COUNT(*) FROM insider_transactions
        WHERE ticker = ? AND transaction_type = 'buy'
    """, (ticker,))
    count = cursor.fetchone()[0]
    return count > 0


def adviser_on_board(ticker: str, db) -> bool:
    """Check if political adviser is on board."""
    events = db.get_policy_events(ticker)
    return any(e['event_type'] == 'adviser_on_board' for e in events)


def white_house_meeting(ticker: str, db) -> bool:
    """Check if company had White House meeting."""
    events = db.get_policy_events(ticker)
    return any(e['event_type'] == 'white_house_meeting' for e in events)


def get_exim_loi(ticker: str, db) -> float:
    """Get EXIM Bank LOI amount."""
    events = db.get_policy_events(ticker)
    for event in events:
        if event['event_type'] == 'exim_loi':
            return event.get('event_value', 0)
    return 0
