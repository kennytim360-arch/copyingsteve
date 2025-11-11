"""Confidence scoring for data signals."""

from typing import Dict, Any
import logging

logger = logging.getLogger(__name__)


def calculate_confidence(signal_type: str, data: Dict[str, Any]) -> float:
    """
    Calculate confidence score for a signal based on data quality.

    Args:
        signal_type: 'policy', 'institutional', or 'velocity'
        data: The scraped data for the signal

    Returns:
        Confidence score between 0.0 and 1.0
    """
    if signal_type == 'policy':
        # Policy signals are binary: either announced or not
        # High confidence (1.0) if source is official government
        if data.get('source') in ['whitehouse', 'ustr', 'defense', 'exim', 'usgs']:
            return 1.0
        return 0.8  # Lower confidence for secondary sources

    elif signal_type == 'institutional':
        # Institutional signals are machine-readable from SEC filings
        # Confidence depends on data freshness and completeness
        confidence = 0.9  # Base confidence

        # Check data freshness
        if not data.get('filing_date'):
            confidence -= 0.1

        # Check data completeness
        if not data.get('stake_percent') and not data.get('dollar_value'):
            confidence -= 0.2

        return max(0.0, min(1.0, confidence))

    elif signal_type == 'velocity':
        # Velocity signals require domain expertise to interpret
        # Lower base confidence (0.6) unless verified
        confidence = 0.6  # Base confidence

        # Increase confidence if we have specific dates or dollar amounts
        if data.get('operational_date'):
            confidence += 0.1

        if data.get('verified'):
            confidence += 0.2

        return max(0.0, min(1.0, confidence))

    else:
        logger.warning(f"Unknown signal type: {signal_type}")
        return 0.5


def requires_manual_review(signal_type: str, confidence: float) -> bool:
    """
    Determine if a signal requires manual review based on confidence.

    Args:
        signal_type: 'policy', 'institutional', or 'velocity'
        confidence: Confidence score

    Returns:
        True if manual review is required
    """
    # Velocity signals with confidence < 0.7 always require review
    if signal_type == 'velocity' and confidence < 0.7:
        return True

    # Any signal with confidence < 0.6 requires review
    if confidence < 0.6:
        return True

    return False


def adjust_score_for_confidence(score: int, confidence: float, signal_type: str) -> int:
    """
    Adjust a score based on confidence level.

    Low-confidence signals may be downgraded until verified.

    Args:
        score: The calculated score
        confidence: Confidence level
        signal_type: 'policy', 'institutional', or 'velocity'

    Returns:
        Adjusted score
    """
    if requires_manual_review(signal_type, confidence):
        # Downgrade score by 50% for signals requiring review
        return int(score * 0.5)

    return score
