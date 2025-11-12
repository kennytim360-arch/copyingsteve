"""Signal generation and portfolio management module."""

from .generator import generate_signal, calculate_total_score, generate_all_signals
from .portfolio import enforce_portfolio_constraints, check_replacement_opportunities

__all__ = [
    'generate_signal',
    'calculate_total_score',
    'generate_all_signals',
    'enforce_portfolio_constraints',
    'check_replacement_opportunities'
]
