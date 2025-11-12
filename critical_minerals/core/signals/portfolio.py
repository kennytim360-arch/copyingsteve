"""Portfolio constraint enforcement and replacement logic."""

from typing import Dict, List, Any, Tuple, Optional
import yaml
from pathlib import Path
import logging

logger = logging.getLogger(__name__)


def load_config() -> Dict:
    """Load configuration from config.yaml."""
    config_path = Path(__file__).parent.parent.parent / 'config' / 'config.yaml'
    with open(config_path, 'r') as f:
        return yaml.safe_load(f)


def get_ticker_sector(ticker: str) -> str:
    """
    Map ticker to its sector for concentration limits.

    Sectors:
    - us_refiner: MP, UUUU
    - asx_feedstock: LYSCF, VHM, ARAUF, etc.
    - lithium: LAC, ABAT
    - graphite: WWR, GPHOF
    - deepsea: TMC, VAL
    - uranium: UUUU
    """
    config = load_config()

    # US refiners
    if ticker in ['MP', 'UUUU']:
        return 'us_refiner'

    # ASX feedstock
    if ticker in config['ticker_universe']['asx_feedstock']:
        return 'asx_feedstock'

    # Lithium
    if ticker in ['LAC', 'ABAT']:
        return 'lithium'

    # Graphite
    if ticker in ['WWR', 'GPHOF']:
        return 'graphite'

    # Deep sea
    if ticker in ['TMC', 'VAL']:
        return 'deepsea'

    # Uranium (UUUU counts as both us_refiner and uranium)
    if ticker == 'UUUU':
        return 'uranium'

    return 'other'


def enforce_portfolio_constraints(new_signal: Dict[str, Any],
                                 current_positions: List[Dict[str, Any]]) -> Tuple[str, Optional[List[str]], Optional[str]]:
    """
    Enforce portfolio constraints and generate replacement suggestions.

    Rules:
    - Max 5 positions total
    - Sector limits (see config.yaml)
    - ULTRA_BUY can replace multiple weak positions
    - Standard BUY must beat lowest by 10 points

    Args:
        new_signal: New signal being considered
        current_positions: List of current position signals

    Returns:
        Tuple of (action, tickers_to_replace, reason)
        - action: "ENTER", "REPLACE_SUGGESTED", "REPLACE_MULTIPLE_SUGGESTED", "AVOID_SIGNAL"
        - tickers_to_replace: List of ticker symbols to replace (or None)
        - reason: Explanation string
    """
    config = load_config()
    max_positions = config['portfolio_constraints']['max_positions']
    sector_limits = config['portfolio_constraints']['sector_limits']

    new_ticker = new_signal['ticker']
    new_score = new_signal['score']
    new_sector = get_ticker_sector(new_ticker)

    # Check if already in portfolio
    if any(p['ticker'] == new_ticker for p in current_positions):
        return "HOLD", None, "Already in portfolio"

    # Check sector limits
    sector_count = sum(1 for p in current_positions if get_ticker_sector(p['ticker']) == new_sector)
    sector_limit = sector_limits.get(new_sector, 999)

    if sector_count >= sector_limit:
        # Check if we can replace a weaker position in the same sector
        same_sector_positions = [p for p in current_positions if get_ticker_sector(p['ticker']) == new_sector]
        if same_sector_positions:
            weakest_in_sector = min(same_sector_positions, key=lambda x: x['score'])
            if new_score > weakest_in_sector['score'] + 10:
                return "REPLACE_SUGGESTED", [weakest_in_sector['ticker']], \
                       f"Replace weaker {new_sector} position (sector limit reached)"

        return "AVOID_SIGNAL", None, f"Sector limit reached for {new_sector}"

    # Check max positions
    if len(current_positions) >= max_positions:
        # Portfolio is full - check replacement opportunities

        # ULTRA_BUY (>= 90) can replace multiple weak positions
        if new_score >= 90:
            weak_positions = [p for p in current_positions if p['score'] < 90]

            if len(weak_positions) >= 2:
                # Suggest replacing 2 weakest
                weak_positions.sort(key=lambda x: x['score'])
                return "REPLACE_MULTIPLE_SUGGESTED", \
                       [p['ticker'] for p in weak_positions[:2]], \
                       f"ULTRA_BUY: Replace 2 weak positions (scores: {weak_positions[0]['score']}, {weak_positions[1]['score']})"

            elif len(weak_positions) == 1:
                return "REPLACE_SUGGESTED", \
                       [weak_positions[0]['ticker']], \
                       f"ULTRA_BUY: Replace weak position (score: {weak_positions[0]['score']})"

        # Standard BUY must beat lowest by 10 points
        lowest = min(current_positions, key=lambda x: x['score'])
        if new_score > lowest['score'] + 10:
            return "REPLACE_SUGGESTED", \
                   [lowest['ticker']], \
                   f"Replace lowest position (score: {lowest['score']} vs {new_score})"

        return "AVOID_SIGNAL", None, "Portfolio full, no valid replacement"

    # Portfolio has room
    return "ENTER", None, "Portfolio has capacity"


def check_replacement_opportunities(all_signals: List[Dict[str, Any]],
                                   current_positions: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """
    Check all signals for replacement opportunities.

    Args:
        all_signals: All generated signals
        current_positions: Current portfolio positions

    Returns:
        List of replacement suggestions
    """
    suggestions = []

    # Get tickers currently in portfolio
    position_tickers = [p['ticker'] for p in current_positions]

    # Check signals not in portfolio
    for signal in all_signals:
        if signal['ticker'] in position_tickers:
            continue

        # Only consider BUY and ULTRA_BUY signals
        if signal['signal'] not in ['BUY_SIGNAL', 'ULTRA_BUY']:
            continue

        action, replace_tickers, reason = enforce_portfolio_constraints(signal, current_positions)

        if action in ['REPLACE_SUGGESTED', 'REPLACE_MULTIPLE_SUGGESTED']:
            suggestions.append({
                'new_ticker': signal['ticker'],
                'new_score': signal['score'],
                'action': action,
                'replace_tickers': replace_tickers,
                'reason': reason,
                'score_improvement': signal['score'] - sum(
                    p['score'] for p in current_positions if p['ticker'] in replace_tickers
                )
            })

    # Sort by score improvement (descending)
    suggestions.sort(key=lambda x: x['score_improvement'], reverse=True)

    return suggestions


def get_sector_allocation(positions: List[Dict[str, Any]]) -> Dict[str, List[str]]:
    """
    Get current sector allocation from positions.

    Args:
        positions: List of position signals

    Returns:
        Dictionary mapping sector to list of tickers
    """
    allocation = {}

    for position in positions:
        ticker = position['ticker']
        sector = get_ticker_sector(ticker)

        if sector not in allocation:
            allocation[sector] = []

        allocation[sector].append(ticker)

    return allocation


def validate_portfolio(positions: List[Dict[str, Any]]) -> Tuple[bool, List[str]]:
    """
    Validate portfolio against all constraints.

    Args:
        positions: List of position signals

    Returns:
        Tuple of (is_valid, violations)
    """
    config = load_config()
    max_positions = config['portfolio_constraints']['max_positions']
    sector_limits = config['portfolio_constraints']['sector_limits']

    violations = []

    # Check max positions
    if len(positions) > max_positions:
        violations.append(f"Exceeds max positions: {len(positions)} > {max_positions}")

    # Check sector limits
    sector_allocation = get_sector_allocation(positions)
    for sector, tickers in sector_allocation.items():
        limit = sector_limits.get(sector, 999)
        if len(tickers) > limit:
            violations.append(
                f"Exceeds {sector} limit: {len(tickers)} > {limit} (tickers: {', '.join(tickers)})"
            )

    is_valid = len(violations) == 0

    return is_valid, violations
