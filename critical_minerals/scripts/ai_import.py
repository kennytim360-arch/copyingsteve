"""
AI-Assisted Data Import Script for Critical Minerals Signal Generator

USAGE:
1. Get AI-generated data compilation (using the prompt in AI_DATA_COLLECTION_GUIDE.md)
2. Paste the AI output into ai_data_output.py
3. Run: python ai_import.py

This script imports policy events, institutional holdings, and velocity events
from AI-generated Python data structures into the database.
"""

import sys
from datetime import datetime
from pathlib import Path
import logging

# Add parent directory to path to import core modules
sys.path.insert(0, str(Path(__file__).parent.parent))

from core.database import Database

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def import_policy_events(db: Database, policy_events: list) -> int:
    """
    Import policy events from AI-generated data.

    Args:
        db: Database instance
        policy_events: List of policy event dictionaries

    Returns:
        Number of events imported
    """
    count = 0

    for event in policy_events:
        try:
            # Map event types to database schema
            event_type_mapping = {
                'section_232_tariff': 'section_232_tariff',
                'section_232_investigation': 'section_232_investigation',
                'dash_grant': 'dash_grant',
                'fast41_permit': 'fast41_permit',
                'fast41_draft_eis': 'fast41_draft_eis',
                'usgs_risk_high': 'usgs_risk_high',
                'usgs_risk_medium': 'usgs_risk_medium',
                'trade_talks': 'trade_talks',
                'exim_loi': 'exim_loi',
                'adviser_on_board': 'adviser_on_board',
                'white_house_meeting': 'white_house_meeting'
            }

            event_type = event_type_mapping.get(event['event_type'], event['event_type'])

            # Check if manual review is needed
            if event.get('manual_review', False):
                logger.warning(f"⚠️  {event['ticker']}: Manual review required - {event.get('details', '')}")

            # Check AI confidence
            confidence = event.get('ai_confidence', 1.0)
            if confidence < 0.8:
                logger.warning(f"⚠️  {event['ticker']}: Low AI confidence ({confidence}) - verify source")

            # Import event
            db.save_policy_event(
                ticker=event['ticker'],
                event_type=event_type,
                event_date=event['event_date'],
                event_value=event.get('event_value'),
                source_url=event.get('source_url'),
                source_quote=event.get('details', ''),
                expires_at=event.get('expires_at')
            )

            logger.info(f"✓ Imported policy event: {event['ticker']} - {event_type} (+{event.get('points_added', 0)} pts)")
            count += 1

        except Exception as e:
            logger.error(f"✗ Error importing policy event for {event.get('ticker', 'UNKNOWN')}: {e}")

    return count


def import_institutional_holdings(db: Database, institutional_holdings: list) -> int:
    """
    Import institutional holdings from AI-generated data.

    Args:
        db: Database instance
        institutional_holdings: List of institutional holding dictionaries

    Returns:
        Number of holdings imported
    """
    count = 0

    for holding in institutional_holdings:
        try:
            # Determine change type
            qoq_change = holding.get('qoq_change', 0)
            if qoq_change > 0:
                change_type = 'increased'
            elif qoq_change < 0:
                change_type = 'decreased'
            else:
                change_type = 'new_position'

            # Check AI confidence
            confidence = holding.get('ai_confidence', 1.0)
            if confidence < 0.8:
                logger.warning(f"⚠️  {holding['ticker']}: Low AI confidence ({confidence}) - verify source")

            # Import holding
            db.save_institutional_holding(
                ticker=holding['ticker'],
                filing_date=holding.get('filing_date', datetime.now().strftime('%Y-%m-%d')),
                institution=holding.get('institution'),
                stake_percent=holding.get('stake_percent'),
                dollar_value=holding.get('dollar_value'),
                shares=holding.get('shares'),
                change_type=change_type,
                source_type=holding.get('source_type', '13f'),
                source_url=holding.get('source_url')
            )

            logger.info(f"✓ Imported institutional holding: {holding['ticker']} - {holding.get('institution')} {holding.get('stake_percent')}% (+{holding.get('points_added', 0)} pts)")
            count += 1

        except Exception as e:
            logger.error(f"✗ Error importing institutional holding for {holding.get('ticker', 'UNKNOWN')}: {e}")

    return count


def import_insider_transactions(db: Database, insider_transactions: list) -> int:
    """
    Import insider transactions from AI-generated data.

    Args:
        db: Database instance
        insider_transactions: List of insider transaction dictionaries

    Returns:
        Number of transactions imported
    """
    count = 0

    for txn in insider_transactions:
        try:
            cursor = db.conn.cursor()
            cursor.execute("""
                INSERT INTO insider_transactions
                (ticker, transaction_date, insider_name, transaction_type,
                 dollar_value, shares, source_url)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """, (
                txn['ticker'],
                txn.get('transaction_date', datetime.now().strftime('%Y-%m-%d')),
                txn.get('insider_name'),
                txn.get('transaction_type', 'buy'),
                txn.get('dollar_value'),
                txn.get('shares'),
                txn.get('source_url')
            ))
            db.conn.commit()

            logger.info(f"✓ Imported insider transaction: {txn['ticker']} - {txn.get('insider_name')} {txn.get('transaction_type')} ${txn.get('dollar_value', 0):,.0f}")
            count += 1

        except Exception as e:
            logger.error(f"✗ Error importing insider transaction for {txn.get('ticker', 'UNKNOWN')}: {e}")

    return count


def import_velocity_events(db: Database, velocity_events: list) -> int:
    """
    Import velocity events from AI-generated data.

    Args:
        db: Database instance
        velocity_events: List of velocity event dictionaries

    Returns:
        Number of events imported
    """
    count = 0

    for event in velocity_events:
        try:
            # Map event types
            event_type_mapping = {
                'operational_timeline': 'operational_date',
                'operational_date': 'operational_date',
                'fast41_active': 'fast41_active',
                'chinese_divestment': 'chinese_divestment',
                'asx_feedstock': 'asx_feedstock'
            }

            event_type = event_type_mapping.get(event['event_type'], event['event_type'])

            # Check if manual review is needed
            if event.get('manual_review', False):
                logger.warning(f"⚠️  {event['ticker']}: Manual review required - {event.get('details', '')}")

            # Check AI confidence
            confidence = event.get('ai_confidence', 0.6)
            if confidence < 0.6:
                logger.warning(f"⚠️  {event['ticker']}: Low AI confidence ({confidence}) - verify source")

            # Import event
            db.save_velocity_event(
                ticker=event['ticker'],
                event_type=event_type,
                event_date=event.get('event_date', datetime.now().strftime('%Y-%m-%d')),
                event_value=event.get('event_value'),
                source_url=event.get('source_url'),
                confidence=confidence
            )

            logger.info(f"✓ Imported velocity event: {event['ticker']} - {event_type} (+{event.get('points_added', 0)} pts)")
            count += 1

        except Exception as e:
            logger.error(f"✗ Error importing velocity event for {event.get('ticker', 'UNKNOWN')}: {e}")

    return count


def main():
    """Main import function."""
    logger.info("=" * 80)
    logger.info("AI-ASSISTED DATA IMPORT")
    logger.info("=" * 80)

    # Check if ai_data_output.py exists
    data_file = Path(__file__).parent / 'ai_data_output.py'

    if not data_file.exists():
        logger.error("❌ ai_data_output.py not found!")
        logger.error("Please create ai_data_output.py with AI-generated data")
        logger.error("See AI_DATA_COLLECTION_GUIDE.md for instructions")
        return 1

    # Import the AI-generated data
    try:
        # Add current directory to path
        sys.path.insert(0, str(Path(__file__).parent))
        from ai_data_output import (
            policy_events,
            institutional_holdings,
            velocity_events
        )

        # Optional: insider transactions
        try:
            from ai_data_output import insider_transactions
        except ImportError:
            insider_transactions = []

    except ImportError as e:
        logger.error(f"❌ Error importing ai_data_output.py: {e}")
        logger.error("Make sure ai_data_output.py contains: policy_events, institutional_holdings, velocity_events")
        return 1

    # Import data into database
    with Database() as db:
        logger.info(f"\nImporting {len(policy_events)} policy events...")
        policy_count = import_policy_events(db, policy_events)

        logger.info(f"\nImporting {len(institutional_holdings)} institutional holdings...")
        institutional_count = import_institutional_holdings(db, institutional_holdings)

        logger.info(f"\nImporting {len(insider_transactions)} insider transactions...")
        insider_count = import_insider_transactions(db, insider_transactions)

        logger.info(f"\nImporting {len(velocity_events)} velocity events...")
        velocity_count = import_velocity_events(db, velocity_events)

    # Summary
    logger.info("\n" + "=" * 80)
    logger.info("IMPORT SUMMARY")
    logger.info("=" * 80)
    logger.info(f"✓ Policy events imported: {policy_count}/{len(policy_events)}")
    logger.info(f"✓ Institutional holdings imported: {institutional_count}/{len(institutional_holdings)}")
    logger.info(f"✓ Insider transactions imported: {insider_count}/{len(insider_transactions)}")
    logger.info(f"✓ Velocity events imported: {velocity_count}/{len(velocity_events)}")
    logger.info("=" * 80)

    total_imported = policy_count + institutional_count + insider_count + velocity_count
    total_attempted = len(policy_events) + len(institutional_holdings) + len(insider_transactions) + len(velocity_events)

    if total_imported == total_attempted:
        logger.info("✅ All data imported successfully!")
        logger.info("\nNext step: Run signal generator")
        logger.info("  python main.py --manual")
        return 0
    else:
        logger.warning(f"⚠️  {total_attempted - total_imported} items failed to import")
        logger.warning("Check logs above for errors")
        return 1


if __name__ == '__main__':
    sys.exit(main())
