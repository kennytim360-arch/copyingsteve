"""Alert formatting utilities."""

from typing import Dict, List, Any
import json


def format_signal_alert(signal: Dict[str, Any]) -> str:
    """
    Format a single signal for alert display.

    Args:
        signal: Signal dictionary

    Returns:
        Formatted string
    """
    ticker = signal['ticker']
    score = signal['score']
    signal_type = signal['signal']
    reason = signal['reason']

    output = f"""
=== {signal_type}: {ticker} ===
Score: {score}/110

Breakdown:
  Policy: {signal['policy_score']}/30
  Institutional: {signal['institutional_score']}/40
  Velocity: {signal['velocity_score']}/30
  Bonuses: {signal['bonus_score']}/20

Action: {reason}
"""

    if signal['risk_flags']:
        output += f"\nRisk Flags:\n"
        for flag in signal['risk_flags']:
            output += f"  ⚠️ {flag}\n"

    if signal['source_quotes']:
        output += f"\nKey Data Points:\n"
        for quote in signal['source_quotes'][:5]:
            output += f"  • {quote}\n"

    if signal.get('execution_guidance'):
        output += f"\nExecution Guidance: {signal['execution_guidance']}\n"

    return output


def format_digest(signals: List[Dict[str, Any]]) -> str:
    """
    Format a digest of multiple signals.

    Args:
        signals: List of signal dictionaries

    Returns:
        Formatted string
    """
    output = f"""
=== CRITICAL MINERALS SIGNAL DIGEST ===
Total Tickers: {len(signals)}

"""

    # Group by signal type
    by_signal = {}
    for signal in signals:
        signal_type = signal['signal']
        if signal_type not in by_signal:
            by_signal[signal_type] = []
        by_signal[signal_type].append(signal)

    # Summary
    output += "Summary:\n"
    for signal_type in ["ULTRA_BUY", "BUY_SIGNAL", "WATCH_SIGNAL", "HOLD_SIGNAL", "AVOID_SIGNAL"]:
        count = len(by_signal.get(signal_type, []))
        if count > 0:
            output += f"  {signal_type}: {count}\n"

    output += "\n"

    # Top 10
    output += "Top 10 Tickers:\n"
    for i, signal in enumerate(signals[:10], 1):
        output += f"  {i}. {signal['ticker']} - {signal['score']}/110 ({signal['signal']})\n"

    return output


def format_json_output(signals: List[Dict[str, Any]]) -> str:
    """
    Format signals as JSON (for daily 06:00 ET output).

    Args:
        signals: List of signal dictionaries

    Returns:
        JSON string
    """
    return json.dumps(signals, indent=2, default=str)


def format_replacement_suggestions(suggestions: List[Dict[str, Any]]) -> str:
    """
    Format portfolio replacement suggestions.

    Args:
        suggestions: List of replacement suggestion dictionaries

    Returns:
        Formatted string
    """
    if not suggestions:
        return "No replacement opportunities available.\n"

    output = "=== PORTFOLIO REPLACEMENT SUGGESTIONS ===\n\n"

    for i, suggestion in enumerate(suggestions, 1):
        output += f"{i}. Replace {', '.join(suggestion['replace_tickers'])} with {suggestion['new_ticker']}\n"
        output += f"   Score improvement: +{suggestion['score_improvement']} points\n"
        output += f"   Reason: {suggestion['reason']}\n\n"

    return output
