"""Bonus scoring (0-20 points, stackable)."""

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


def calculate_bonus_score(ticker: str, db) -> Dict[str, Any]:
    """
    Calculate bonus score for a ticker (0-20 points, stackable).

    Bonuses:
    - Defense-relevant minerals (heavy rare earths, cobalt, tungsten, graphite): +10 points
    - Supply moat MONOPOLY: +10 points
    - Supply moat UNIQUE_PROCESS: +5 points

    Total possible: 20 points (all bonuses stack)

    Args:
        ticker: Stock ticker symbol
        db: Database instance with connection

    Returns:
        Dictionary with score, breakdown, and source quotes
    """
    config = load_config()
    defense_minerals_map = config.get('defense_minerals', {})
    supply_moats_map = config.get('supply_moats', {})

    bonus = 0
    breakdown = {}
    source_quotes = []

    # Defense relevance bonus (+10)
    defense_bonus = 0
    if ticker in defense_minerals_map:
        minerals = defense_minerals_map[ticker]
        defense_minerals_list = config['scoring']['bonuses']['defense_minerals']

        # Check if any mineral is defense-relevant
        for mineral in minerals:
            if mineral in defense_minerals_list:
                defense_bonus = 10
                source_quotes.append(
                    f"Defense-critical mineral: {mineral.replace('_', ' ').title()}"
                )
                break

    bonus += defense_bonus
    breakdown['defense_relevance'] = defense_bonus

    # Supply moat bonus (+10 monopoly, +5 unique process)
    moat_bonus = 0
    if ticker in supply_moats_map:
        moat_type = supply_moats_map[ticker]

        if moat_type == "MONOPOLY":
            moat_bonus = config['scoring']['bonuses']['supply_moat_monopoly']
            source_quotes.append("Supply moat: Domestic monopoly position")
        elif moat_type == "UNIQUE_PROCESS":
            moat_bonus = config['scoring']['bonuses']['supply_moat_unique_process']
            source_quotes.append("Supply moat: Unique processing capability")

    bonus += moat_bonus
    breakdown['supply_moat'] = moat_bonus

    breakdown['total'] = bonus

    return {
        'score': bonus,
        'breakdown': breakdown,
        'source_quotes': source_quotes
    }


def mineral_in(ticker: str, mineral_list: List[str]) -> bool:
    """Check if ticker produces any mineral in the given list."""
    config = load_config()
    defense_minerals_map = config.get('defense_minerals', {})

    if ticker not in defense_minerals_map:
        return False

    ticker_minerals = defense_minerals_map[ticker]
    return any(mineral in mineral_list for mineral in ticker_minerals)


def get_supply_moat(ticker: str) -> str:
    """Get supply moat type for ticker."""
    config = load_config()
    supply_moats_map = config.get('supply_moats', {})
    return supply_moats_map.get(ticker, '')
