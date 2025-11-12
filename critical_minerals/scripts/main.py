"""Main scheduler and execution logic for Critical Minerals Signal Generator.

This is the primary entry point for the system. It handles:
- Data collection from all sources
- Signal generation for all tickers
- Alert dispatching (urgent, high, low priority)
- JSON output generation
- Scheduling (daily 06:00 ET, daily 21:00 ET, weekly Monday)
"""

import os
import sys
import json
import logging
from datetime import datetime
from pathlib import Path
import yaml

# Add parent directory to path to import core modules
sys.path.insert(0, str(Path(__file__).parent.parent))

from core.database import Database
from core.data.scrapers import scrape_all_sources
from core.signals.generator import generate_all_signals
from core.signals.portfolio import check_replacement_opportunities
from core.alerts.discord import send_discord_alert
from core.alerts.email import send_email_alert
from core.alerts.formatter import format_json_output, format_replacement_suggestions

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('critical_minerals.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)


def load_config() -> dict:
    """Load configuration from config.yaml."""
    config_path = Path(__file__).parent.parent / 'config' / 'config.yaml'
    with open(config_path, 'r') as f:
        return yaml.safe_load(f)


def collect_data():
    """
    Collect data from all sources (Tier 1, 2, 3).

    This function should be run daily at 06:00 ET for policy/velocity
    and at 21:00 ET for institutional data.
    """
    logger.info("=" * 80)
    logger.info("Starting data collection...")
    logger.info("=" * 80)

    try:
        data = scrape_all_sources()
        logger.info(f"Data collection complete. Timestamp: {data['timestamp']}")
        logger.info(f"  Policy events: {len(data['policy'])}")
        logger.info(f"  Institutional data: {len(data['institutional'])} tickers")
        logger.info(f"  Velocity events: {len(data['velocity'])}")
        return data

    except Exception as e:
        logger.error(f"Error collecting data: {e}")
        return None


def generate_signals_and_alerts():
    """
    Generate signals for all tickers and send appropriate alerts.

    This is the main daily execution (06:00 ET).
    """
    logger.info("=" * 80)
    logger.info("Generating signals for all tickers...")
    logger.info("=" * 80)

    with Database() as db:
        # Generate all signals
        signals = generate_all_signals(db)

        logger.info(f"Generated {len(signals)} signals")

        # Save JSON output
        output_path = f"signals_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        with open(output_path, 'w') as f:
            f.write(format_json_output(signals))
        logger.info(f"Saved JSON output to {output_path}")

        # Process alerts
        process_alerts(signals)

        # Check portfolio replacement opportunities
        # Note: This assumes we have a way to track current positions
        # For now, we'll use the top 5 BUY/ULTRA_BUY signals as "current positions"
        current_positions = [s for s in signals if s['signal'] in ['BUY_SIGNAL', 'ULTRA_BUY']][:5]
        suggestions = check_replacement_opportunities(signals, current_positions)

        if suggestions:
            logger.info("\n" + format_replacement_suggestions(suggestions))

        return signals


def process_alerts(signals: list):
    """
    Process and send alerts based on signal priority.

    Alert levels:
    - URGENT: ULTRA_BUY (>=90) or EXIT_SIGNAL (real-time)
    - HIGH: Top 3 BUY/WATCH signals (daily 06:00 ET)
    - LOW: Weekly digest (Monday 06:00 ET)
    """
    logger.info("Processing alerts...")

    # Collect urgent signals
    urgent_signals = []
    for signal in signals:
        if signal['score'] >= 90 or signal['signal'] == 'EXIT_SIGNAL':
            urgent_signals.append(signal)

    # Send urgent alerts
    if urgent_signals:
        if len(urgent_signals) > 2:
            # Digest mode
            logger.info(f"Sending URGENT DIGEST: {len(urgent_signals)} critical signals")
            send_discord_alert("urgent_digest", urgent_signals)
            send_email_alert("urgent_digest", urgent_signals)
        else:
            # Individual alerts
            for signal in urgent_signals:
                logger.info(f"Sending URGENT alert: {signal['ticker']} ({signal['signal']})")
                send_discord_alert("urgent", signal)
                send_email_alert("urgent", signal)

    # Send HIGH priority alerts (top 3 BUY/WATCH)
    top_signals = [s for s in signals if s['signal'] in ['BUY_SIGNAL', 'WATCH_SIGNAL']][:3]
    if top_signals:
        logger.info(f"Sending HIGH priority alerts: {len(top_signals)} top signals")
        send_discord_alert("high", top_signals)
        send_email_alert("high", top_signals)

    # Weekly digest (check if it's Monday)
    if datetime.now().weekday() == 0:  # Monday
        logger.info("Sending WEEKLY DIGEST")
        send_discord_alert("low", signals)
        send_email_alert("low", signals)


def run_daily_morning():
    """
    Run daily morning routine (06:00 ET).

    Tasks:
    1. Collect policy and velocity data (Tier 1 & 3)
    2. Generate signals for all tickers
    3. Send alerts (urgent, high, weekly if Monday)
    4. Output JSON
    """
    logger.info("=" * 80)
    logger.info("DAILY MORNING ROUTINE (06:00 ET)")
    logger.info("=" * 80)

    # Collect data
    collect_data()

    # Generate signals and alerts
    signals = generate_signals_and_alerts()

    logger.info("Daily morning routine complete")
    return signals


def run_daily_evening():
    """
    Run daily evening routine (21:00 ET).

    Tasks:
    1. Collect institutional data (Tier 2)
    2. Update signals if institutional data changed significantly
    """
    logger.info("=" * 80)
    logger.info("DAILY EVENING ROUTINE (21:00 ET)")
    logger.info("=" * 80)

    # Collect institutional data only
    logger.info("Collecting institutional data...")
    collect_data()  # Would need to be modified to only collect institutional

    logger.info("Daily evening routine complete")


def run_manual():
    """
    Run manual execution (on-demand).

    This is useful for testing and manual signal generation.
    """
    logger.info("=" * 80)
    logger.info("MANUAL EXECUTION")
    logger.info("=" * 80)

    signals = generate_signals_and_alerts()

    # Print summary
    print("\n" + "=" * 80)
    print("SIGNAL SUMMARY")
    print("=" * 80)

    by_signal = {}
    for signal in signals:
        signal_type = signal['signal']
        if signal_type not in by_signal:
            by_signal[signal_type] = []
        by_signal[signal_type].append(signal)

    for signal_type in ["ULTRA_BUY", "BUY_SIGNAL", "WATCH_SIGNAL", "HOLD_SIGNAL", "AVOID_SIGNAL"]:
        count = len(by_signal.get(signal_type, []))
        if count > 0:
            print(f"{signal_type}: {count}")
            for signal in by_signal[signal_type]:
                print(f"  {signal['ticker']} - {signal['score']}/110")

    print("=" * 80)

    return signals


def main():
    """Main entry point with command-line interface."""
    import argparse

    parser = argparse.ArgumentParser(
        description='Critical Minerals Signal Generator',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Run manual signal generation
  python main.py --manual

  # Run daily morning routine (06:00 ET)
  python main.py --daily-morning

  # Run daily evening routine (21:00 ET)
  python main.py --daily-evening

  # Collect data only
  python main.py --collect-data

Scheduling:
  Use cron to schedule automatic execution:
    0 6 * * * cd /path/to/critical_minerals && python main.py --daily-morning
    0 21 * * * cd /path/to/critical_minerals && python main.py --daily-evening
        """
    )

    parser.add_argument('--manual', action='store_true',
                       help='Run manual execution (generate signals now)')
    parser.add_argument('--daily-morning', action='store_true',
                       help='Run daily morning routine (06:00 ET)')
    parser.add_argument('--daily-evening', action='store_true',
                       help='Run daily evening routine (21:00 ET)')
    parser.add_argument('--collect-data', action='store_true',
                       help='Collect data only (no signal generation)')

    args = parser.parse_args()

    try:
        if args.daily_morning:
            run_daily_morning()
        elif args.daily_evening:
            run_daily_evening()
        elif args.collect_data:
            collect_data()
        elif args.manual:
            run_manual()
        else:
            parser.print_help()
            return 1

        return 0

    except Exception as e:
        logger.error(f"Execution failed: {e}", exc_info=True)
        return 1


if __name__ == '__main__':
    sys.exit(main())
