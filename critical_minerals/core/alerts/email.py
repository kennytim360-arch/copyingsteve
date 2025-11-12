"""Email alert integration."""

import smtplib
import os
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from typing import Dict, List, Any
import logging
from .formatter import format_signal_alert, format_digest

logger = logging.getLogger(__name__)


def send_email_alert(alert_type: str, data: Any) -> bool:
    """
    Send alert via email.

    Args:
        alert_type: Type of alert ("urgent", "high", "low", "urgent_digest")
        data: Alert data (signal dict or list of signals)

    Returns:
        True if successful, False otherwise
    """
    smtp_server = os.getenv('SMTP_SERVER')
    smtp_port = int(os.getenv('SMTP_PORT', '587'))
    smtp_username = os.getenv('SMTP_USERNAME')
    smtp_password = os.getenv('SMTP_PASSWORD')
    from_address = os.getenv('EMAIL_FROM')
    to_addresses = os.getenv('EMAIL_TO', '').split(',')

    if not all([smtp_server, smtp_username, smtp_password, from_address, to_addresses]):
        logger.error("Email configuration incomplete")
        return False

    try:
        # Format the email based on alert type
        if alert_type == "urgent":
            subject, body = format_urgent_email(data)
        elif alert_type == "urgent_digest":
            subject, body = format_urgent_digest_email(data)
        elif alert_type == "high":
            subject, body = format_high_email(data)
        elif alert_type == "low":
            subject, body = format_low_email(data)
        else:
            logger.error(f"Unknown alert type: {alert_type}")
            return False

        # Create message
        msg = MIMEMultipart('alternative')
        msg['Subject'] = subject
        msg['From'] = from_address
        msg['To'] = ', '.join(to_addresses)

        # Add HTML body
        html_part = MIMEText(body, 'html')
        msg.attach(html_part)

        # Send email
        with smtplib.SMTP(smtp_server, smtp_port) as server:
            server.starttls()
            server.login(smtp_username, smtp_password)
            server.send_message(msg)

        logger.info(f"Email alert sent successfully: {alert_type}")
        return True

    except Exception as e:
        logger.error(f"Error sending email alert: {e}")
        return False


def format_urgent_email(signal: Dict[str, Any]) -> tuple:
    """
    Format URGENT email alert (ULTRA_BUY or EXIT_SIGNAL).

    Args:
        signal: Signal dictionary

    Returns:
        Tuple of (subject, html_body)
    """
    ticker = signal['ticker']
    score = signal['score']
    signal_type = signal['signal']
    reason = signal['reason']

    subject = f"🚨 URGENT: {signal_type} - {ticker}"

    html_body = f"""
    <html>
    <head>
        <style>
            body {{ font-family: Arial, sans-serif; }}
            .header {{ background-color: {'#00cc00' if signal_type == 'ULTRA_BUY' else '#cc0000'}; color: white; padding: 20px; }}
            .content {{ padding: 20px; }}
            .score {{ font-size: 24px; font-weight: bold; }}
            .breakdown {{ background-color: #f5f5f5; padding: 15px; margin: 10px 0; }}
            .quotes {{ background-color: #e8f4f8; padding: 15px; margin: 10px 0; }}
            .flags {{ background-color: #fff3cd; padding: 15px; margin: 10px 0; }}
        </style>
    </head>
    <body>
        <div class="header">
            <h1>{signal_type}: {ticker}</h1>
        </div>
        <div class="content">
            <p class="score">Score: {score}/110</p>
            <p><strong>Action:</strong> {reason}</p>

            <div class="breakdown">
                <h3>Score Breakdown</h3>
                <ul>
                    <li>Policy: {signal['policy_score']}/30</li>
                    <li>Institutional: {signal['institutional_score']}/40</li>
                    <li>Velocity: {signal['velocity_score']}/30</li>
                    <li>Bonuses: {signal['bonus_score']}/20</li>
                </ul>
            </div>
    """

    # Add risk flags
    if signal['risk_flags']:
        html_body += f"""
            <div class="flags">
                <h3>⚠️ Risk Flags</h3>
                <ul>
                    {''.join(f'<li>{flag}</li>' for flag in signal['risk_flags'])}
                </ul>
            </div>
        """

    # Add key quotes
    if signal['source_quotes']:
        html_body += f"""
            <div class="quotes">
                <h3>📊 Key Data Points</h3>
                <ul>
                    {''.join(f'<li>{quote}</li>' for quote in signal['source_quotes'][:5])}
                </ul>
            </div>
        """

    # Add execution guidance
    if signal.get('execution_guidance'):
        html_body += f"""
            <p><strong>💡 Execution Guidance:</strong> {signal['execution_guidance']}</p>
        """

    html_body += """
        </div>
    </body>
    </html>
    """

    return subject, html_body


def format_urgent_digest_email(signals: List[Dict[str, Any]]) -> tuple:
    """
    Format URGENT digest email (>2 urgent alerts).

    Args:
        signals: List of signal dictionaries

    Returns:
        Tuple of (subject, html_body)
    """
    count = len(signals)
    subject = f"🔥 URGENT DIGEST: {count} Critical Signals"

    html_body = f"""
    <html>
    <head>
        <style>
            body {{ font-family: Arial, sans-serif; }}
            .header {{ background-color: #ff6600; color: white; padding: 20px; }}
            .content {{ padding: 20px; }}
            .signal-card {{ border: 1px solid #ddd; padding: 15px; margin: 10px 0; }}
        </style>
    </head>
    <body>
        <div class="header">
            <h1>{count} Critical Signals Detected</h1>
        </div>
        <div class="content">
            <p>Multiple high-priority signals today:</p>
    """

    for i, signal in enumerate(signals[:3], 1):
        html_body += f"""
            <div class="signal-card">
                <h3>#{i}: {signal['ticker']} - {signal['signal']}</h3>
                <p><strong>Score:</strong> {signal['score']}/110</p>
                <p>{signal['reason']}</p>
            </div>
        """

    html_body += """
        </div>
    </body>
    </html>
    """

    return subject, html_body


def format_high_email(signals: List[Dict[str, Any]]) -> tuple:
    """
    Format HIGH priority email (daily top 3).

    Args:
        signals: List of top 3 signals

    Returns:
        Tuple of (subject, html_body)
    """
    subject = "📈 Daily Top Signals - Critical Minerals"

    html_body = """
    <html>
    <head>
        <style>
            body { font-family: Arial, sans-serif; }
            .header { background-color: #0099ff; color: white; padding: 20px; }
            .content { padding: 20px; }
            .signal-card { border: 1px solid #ddd; padding: 15px; margin: 10px 0; }
        </style>
    </head>
    <body>
        <div class="header">
            <h1>Daily Top 3 Opportunities</h1>
        </div>
        <div class="content">
    """

    for i, signal in enumerate(signals, 1):
        html_body += f"""
            <div class="signal-card">
                <h3>#{i}: {signal['ticker']} - {signal['signal']}</h3>
                <p><strong>Score:</strong> {signal['score']}/110</p>
                <p>{signal['reason']}</p>
            </div>
        """

    html_body += """
        </div>
    </body>
    </html>
    """

    return subject, html_body


def format_low_email(signals: List[Dict[str, Any]]) -> tuple:
    """
    Format LOW priority email (weekly digest).

    Args:
        signals: All signals

    Returns:
        Tuple of (subject, html_body)
    """
    subject = "📊 Weekly Signal Digest - Critical Minerals"

    html_body = f"""
    <html>
    <head>
        <style>
            body {{ font-family: Arial, sans-serif; }}
            .header {{ background-color: #888888; color: white; padding: 20px; }}
            .content {{ padding: 20px; }}
            table {{ border-collapse: collapse; width: 100%; }}
            th, td {{ border: 1px solid #ddd; padding: 8px; text-align: left; }}
            th {{ background-color: #f2f2f2; }}
        </style>
    </head>
    <body>
        <div class="header">
            <h1>Weekly Signal Digest</h1>
            <p>{len(signals)} tickers analyzed</p>
        </div>
        <div class="content">
            <table>
                <tr>
                    <th>Rank</th>
                    <th>Ticker</th>
                    <th>Score</th>
                    <th>Signal</th>
                </tr>
    """

    for i, signal in enumerate(signals, 1):
        html_body += f"""
                <tr>
                    <td>{i}</td>
                    <td>{signal['ticker']}</td>
                    <td>{signal['score']}/110</td>
                    <td>{signal['signal']}</td>
                </tr>
        """

    html_body += """
            </table>
        </div>
    </body>
    </html>
    """

    return subject, html_body
