"""Discord webhook integration for alerts."""

import requests
import os
from typing import Dict, List, Any
import logging
from .formatter import format_signal_alert, format_digest

logger = logging.getLogger(__name__)


def send_discord_alert(alert_type: str, data: Any) -> bool:
    """
    Send alert via Discord webhook.

    Args:
        alert_type: Type of alert ("urgent", "high", "low", "urgent_digest")
        data: Alert data (signal dict or list of signals)

    Returns:
        True if successful, False otherwise
    """
    webhook_url = os.getenv('DISCORD_WEBHOOK_URL')

    if not webhook_url:
        logger.error("DISCORD_WEBHOOK_URL not configured")
        return False

    try:
        # Format the message based on alert type
        if alert_type == "urgent":
            message = format_urgent_discord_alert(data)
        elif alert_type == "urgent_digest":
            message = format_urgent_digest_discord(data)
        elif alert_type == "high":
            message = format_high_discord_alert(data)
        elif alert_type == "low":
            message = format_low_discord_alert(data)
        else:
            logger.error(f"Unknown alert type: {alert_type}")
            return False

        # Send to Discord
        response = requests.post(webhook_url, json=message, timeout=10)
        response.raise_for_status()

        logger.info(f"Discord alert sent successfully: {alert_type}")
        return True

    except Exception as e:
        logger.error(f"Error sending Discord alert: {e}")
        return False


def format_urgent_discord_alert(signal: Dict[str, Any]) -> Dict:
    """
    Format URGENT alert for Discord (ULTRA_BUY or EXIT_SIGNAL).

    Args:
        signal: Signal dictionary

    Returns:
        Discord webhook payload
    """
    ticker = signal['ticker']
    score = signal['score']
    signal_type = signal['signal']
    reason = signal['reason']

    # Color based on signal type
    color = 0x00FF00 if signal_type == "ULTRA_BUY" else 0xFF0000  # Green or Red

    # Emoji based on signal type
    emoji = "🚀" if signal_type == "ULTRA_BUY" else "⚠️"

    # Build embed
    embed = {
        "title": f"{emoji} {signal_type}: {ticker}",
        "description": f"**Score:** {score}/110\n**Action:** {reason}",
        "color": color,
        "fields": [
            {
                "name": "Score Breakdown",
                "value": f"Policy: {signal['policy_score']}/30\nInstitutional: {signal['institutional_score']}/40\nVelocity: {signal['velocity_score']}/30\nBonuses: {signal['bonus_score']}/20",
                "inline": True
            }
        ],
        "timestamp": signal['generated_at']
    }

    # Add risk flags if any
    if signal['risk_flags']:
        embed['fields'].append({
            "name": "⚠️ Risk Flags",
            "value": "\n".join(signal['risk_flags']),
            "inline": False
        })

    # Add key quotes (max 3)
    if signal['source_quotes']:
        quotes = signal['source_quotes'][:3]
        embed['fields'].append({
            "name": "📊 Key Data Points",
            "value": "\n".join(f"• {q}" for q in quotes),
            "inline": False
        })

    # Add execution guidance
    if signal.get('execution_guidance'):
        embed['fields'].append({
            "name": "💡 Execution Guidance",
            "value": signal['execution_guidance'],
            "inline": False
        })

    return {
        "content": f"@here **URGENT SIGNAL: {ticker}**",
        "embeds": [embed]
    }


def format_urgent_digest_discord(signals: List[Dict[str, Any]]) -> Dict:
    """
    Format URGENT digest for Discord (>2 urgent alerts).

    Args:
        signals: List of signal dictionaries

    Returns:
        Discord webhook payload
    """
    count = len(signals)
    top_signals = signals[:3]  # Show top 3

    # Build embed
    embed = {
        "title": f"🔥 URGENT DIGEST: {count} Critical Signals",
        "description": "Multiple high-priority signals detected today",
        "color": 0xFF6600,  # Orange
        "fields": []
    }

    for i, signal in enumerate(top_signals, 1):
        ticker = signal['ticker']
        score = signal['score']
        signal_type = signal['signal']

        embed['fields'].append({
            "name": f"#{i}: {ticker} ({signal_type})",
            "value": f"**Score:** {score}/110\n{signal['reason'][:100]}...",
            "inline": False
        })

    return {
        "content": f"@here **{count} URGENT SIGNALS**",
        "embeds": [embed]
    }


def format_high_discord_alert(signals: List[Dict[str, Any]]) -> Dict:
    """
    Format HIGH priority alert for Discord (daily top 3).

    Args:
        signals: List of top 3 signals

    Returns:
        Discord webhook payload
    """
    embed = {
        "title": "📈 Daily Top Signals",
        "description": "Top 3 opportunities (BUY/WATCH signals)",
        "color": 0x0099FF,  # Blue
        "fields": []
    }

    for i, signal in enumerate(signals, 1):
        ticker = signal['ticker']
        score = signal['score']
        signal_type = signal['signal']

        embed['fields'].append({
            "name": f"#{i}: {ticker} - {signal_type}",
            "value": f"**Score:** {score}/110\n{signal['reason'][:150]}",
            "inline": False
        })

    return {
        "embeds": [embed]
    }


def format_low_discord_alert(signals: List[Dict[str, Any]]) -> Dict:
    """
    Format LOW priority alert for Discord (weekly digest).

    Args:
        signals: All signals

    Returns:
        Discord webhook payload
    """
    top_10 = signals[:10]

    embed = {
        "title": "📊 Weekly Signal Digest",
        "description": f"All {len(signals)} tickers ranked by score",
        "color": 0x888888,  # Gray
        "fields": []
    }

    # Group by signal type
    by_signal = {}
    for signal in signals:
        signal_type = signal['signal']
        if signal_type not in by_signal:
            by_signal[signal_type] = []
        by_signal[signal_type].append(signal)

    # Add summary
    summary = []
    for signal_type in ["ULTRA_BUY", "BUY_SIGNAL", "WATCH_SIGNAL", "HOLD_SIGNAL", "AVOID_SIGNAL"]:
        count = len(by_signal.get(signal_type, []))
        if count > 0:
            summary.append(f"{signal_type}: {count}")

    embed['fields'].append({
        "name": "Summary",
        "value": "\n".join(summary),
        "inline": False
    })

    # Top 10
    top_10_text = []
    for i, signal in enumerate(top_10, 1):
        top_10_text.append(f"{i}. **{signal['ticker']}** - {signal['score']}/110 ({signal['signal']})")

    embed['fields'].append({
        "name": "Top 10 Tickers",
        "value": "\n".join(top_10_text),
        "inline": False
    })

    return {
        "embeds": [embed]
    }
