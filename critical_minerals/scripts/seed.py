"""Day 1 seeding protocol for Critical Minerals Signal Generator.

This script initializes the database with historical data to prevent
false EXIT signals on the first day of operation.
"""

from datetime import datetime, timedelta
import yaml
from pathlib import Path
import logging
import sys

# Add parent directory to path to import core modules
sys.path.insert(0, str(Path(__file__).parent.parent))

from core.database import Database, init_database
from core.signals.generator import calculate_total_score, generate_signal

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def load_config() -> dict:
    """Load configuration from config.yaml."""
    config_path = Path(__file__).parent.parent / 'config' / 'config.yaml'
    with open(config_path, 'r') as f:
        return yaml.safe_load(f)


def seed_initial_scores(launch_date: datetime = None):
    """
    Reconstruct current scores from observable data and backfill 30 days.

    This prevents false EXIT signals by creating a stable baseline history.

    Args:
        launch_date: Date to use as launch date (default: today)
    """
    if launch_date is None:
        launch_date = datetime.now()

    logger.info(f"Starting Day 1 seeding protocol for launch date: {launch_date.strftime('%Y-%m-%d')}")

    # Initialize database
    logger.info("Initializing database schema...")
    init_database()

    # Get all tickers
    config = load_config()
    all_tickers = []
    for tier in config['ticker_universe'].values():
        all_tickers.extend(tier)

    logger.info(f"Seeding {len(all_tickers)} tickers...")

    with Database() as db:
        for ticker in all_tickers:
            logger.info(f"Seeding {ticker}...")

            try:
                # Calculate Day 1 score from current observable data
                score_data = calculate_total_score(ticker, db)
                score = score_data['total_score']

                logger.info(f"  {ticker} score: {score}/110")
                logger.info(f"    Policy: {score_data['policy_score']}/30")
                logger.info(f"    Institutional: {score_data['institutional_score']}/40")
                logger.info(f"    Velocity: {score_data['velocity_score']}/30")
                logger.info(f"    Bonuses: {score_data['bonus_score']}/20")

                # Backfill 30 days assuming stability (prevents false EXIT signals)
                for i in range(30):
                    backfill_date = launch_date - timedelta(days=i)
                    date_str = backfill_date.strftime('%Y-%m-%d')

                    # Determine signal type based on score
                    if score >= 90:
                        signal_type = "ULTRA_BUY"
                    elif score >= 75:
                        signal_type = "BUY_SIGNAL"
                    elif score >= 60:
                        signal_type = "WATCH_SIGNAL"
                    elif score >= 40:
                        signal_type = "HOLD_SIGNAL"
                    elif score >= 20:
                        signal_type = "AVOID_SIGNAL"
                    else:
                        signal_type = "STRONG_AVOID"

                    # Save to history
                    db.save_score_history(
                        ticker=ticker,
                        date=date_str,
                        score=score,
                        signal=signal_type,
                        policy_score=score_data['policy_score'],
                        institutional_score=score_data['institutional_score'],
                        velocity_score=score_data['velocity_score'],
                        bonus_score=score_data['bonus_score'],
                        confidence_policy=score_data['confidence']['policy'],
                        confidence_institutional=score_data['confidence']['institutional'],
                        confidence_velocity=score_data['confidence']['velocity'],
                        source_quotes=score_data['source_quotes'],
                        reason="SEED" if i > 0 else "SEED_COMPLETE"
                    )

                # Generate and save current signal
                signal = generate_signal(ticker, db, previous_score=score)
                db.save_current_signal(ticker, signal)

                logger.info(f"  ✓ {ticker} seeded successfully ({signal['signal']})")

            except Exception as e:
                logger.error(f"  ✗ Error seeding {ticker}: {e}")
                continue

    logger.info("Seeding complete!")
    logger.info(f"Backfilled 30 days of history for {len(all_tickers)} tickers")
    logger.info("System ready for Day 1 operation")


def seed_sample_data():
    """
    Seed sample data for testing purposes.

    This creates sample policy events, institutional holdings, and velocity events
    for demonstration and testing.
    """
    logger.info("Seeding sample data for testing...")

    with Database() as db:
        # Sample policy events for MP (Materials Project)
        db.save_policy_event(
            ticker='MP',
            event_type='section_232_investigation',
            event_date='2025-10-01',
            source_url='https://example.com',
            source_quote='Section 232 investigation into rare earth imports',
            expires_at='2026-03-30'
        )

        db.save_policy_event(
            ticker='MP',
            event_type='dash_grant',
            event_date='2025-09-15',
            event_value=75000000,
            source_url='https://example.com',
            source_quote='$75M DASH grant for rare earth processing expansion'
        )

        # Sample institutional holding for UUUU
        db.save_institutional_holding(
            ticker='UUUU',
            filing_date='2025-10-15',
            institution='BlackRock',
            stake_percent=10.5,
            dollar_value=150000000,
            shares=5000000,
            change_type='increased',
            source_type='13f',
            source_url='https://example.com'
        )

        # Sample velocity event for LAC
        db.save_velocity_event(
            ticker='LAC',
            event_type='operational_date',
            event_date='2025-11-01',
            event_value='2026-06-30',
            source_url='https://example.com',
            confidence=0.7
        )

        db.save_velocity_event(
            ticker='LAC',
            event_type='fast41_active',
            event_date='2025-08-01',
            source_url='https://example.com',
            confidence=0.8
        )

        # Sample ASX data for LYSCF (Lynas)
        db.save_institutional_holding(
            ticker='LYSCF',
            filing_date='2025-10-01',
            institution='Gina Rinehart',
            stake_percent=9.2,
            dollar_value=200000000,
            source_type='asx_announcement',
            source_url='https://example.com'
        )

        db.save_velocity_event(
            ticker='LYSCF',
            event_type='asx_feedstock',
            event_date='2025-01-01',
            event_value='true',
            source_url='https://example.com',
            confidence=1.0
        )

    logger.info("Sample data seeded successfully!")


def main():
    """Main entry point for seeding script."""
    import argparse

    parser = argparse.ArgumentParser(description='Seed Critical Minerals database')
    parser.add_argument('--sample-data', action='store_true',
                       help='Seed sample data for testing')
    parser.add_argument('--launch-date', type=str,
                       help='Launch date (YYYY-MM-DD), default: today')

    args = parser.parse_args()

    try:
        if args.sample_data:
            seed_sample_data()

        launch_date = None
        if args.launch_date:
            launch_date = datetime.strptime(args.launch_date, '%Y-%m-%d')

        seed_initial_scores(launch_date)

        logger.info("Seeding completed successfully!")
        return 0

    except Exception as e:
        logger.error(f"Seeding failed: {e}")
        return 1


if __name__ == '__main__':
    sys.exit(main())
