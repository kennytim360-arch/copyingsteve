"""
Verification script for AI-generated data

This script checks the AI-generated data for common issues before importing:
- Verifies source URLs are accessible
- Checks date formats
- Validates data completeness
- Flags low-confidence entries
- Identifies entries requiring manual review
"""

import sys
import requests
from pathlib import Path
from datetime import datetime
import logging

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def verify_url(url: str, timeout: int = 10) -> bool:
    """
    Verify a URL is accessible.

    Args:
        url: URL to check
        timeout: Request timeout in seconds

    Returns:
        True if URL is accessible
    """
    try:
        response = requests.head(url, timeout=timeout, allow_redirects=True)
        return response.status_code < 400
    except:
        return False


def verify_date_format(date_str: str) -> bool:
    """
    Verify date is in YYYY-MM-DD format.

    Args:
        date_str: Date string to check

    Returns:
        True if valid format
    """
    try:
        datetime.strptime(date_str, '%Y-%m-%d')
        return True
    except:
        return False


def verify_policy_events(policy_events: list) -> dict:
    """Verify policy events data."""
    issues = []
    warnings = []

    for i, event in enumerate(policy_events):
        # Check required fields
        required_fields = ['ticker', 'event_type', 'event_date']
        for field in required_fields:
            if field not in event:
                issues.append(f"Policy event {i}: Missing required field '{field}'")

        # Check date format
        if 'event_date' in event and not verify_date_format(event['event_date']):
            issues.append(f"Policy event {i}: Invalid date format '{event.get('event_date')}'")

        # Check source URL
        if 'source_url' in event:
            if not verify_url(event['source_url']):
                warnings.append(f"Policy event {i} ({event.get('ticker')}): Source URL not accessible: {event['source_url']}")

        # Check AI confidence
        confidence = event.get('ai_confidence', 1.0)
        if confidence < 0.8:
            warnings.append(f"Policy event {i} ({event.get('ticker')}): Low AI confidence ({confidence})")

        # Check manual review flag
        if event.get('manual_review', False):
            warnings.append(f"Policy event {i} ({event.get('ticker')}): Manual review required")

    return {'issues': issues, 'warnings': warnings}


def verify_institutional_holdings(institutional_holdings: list) -> dict:
    """Verify institutional holdings data."""
    issues = []
    warnings = []

    for i, holding in enumerate(institutional_holdings):
        # Check required fields
        required_fields = ['ticker', 'institution', 'stake_percent']
        for field in required_fields:
            if field not in holding:
                issues.append(f"Institutional holding {i}: Missing required field '{field}'")

        # Validate stake percent
        if 'stake_percent' in holding:
            stake = holding['stake_percent']
            if not (0 <= stake <= 100):
                issues.append(f"Institutional holding {i} ({holding.get('ticker')}): Invalid stake percent {stake}")

        # Check QoQ calculation
        if 'qoq_change' in holding:
            # This is informational, not critical
            qoq = holding['qoq_change']
            warnings.append(f"Institutional holding {i} ({holding.get('ticker')}): Verify QoQ change calculation ({qoq}%)")

        # Check source URL
        if 'source_url' in holding:
            if not verify_url(holding['source_url']):
                warnings.append(f"Institutional holding {i} ({holding.get('ticker')}): Source URL not accessible: {holding['source_url']}")

        # Check AI confidence
        confidence = holding.get('ai_confidence', 0.9)
        if confidence < 0.8:
            warnings.append(f"Institutional holding {i} ({holding.get('ticker')}): Low AI confidence ({confidence})")

    return {'issues': issues, 'warnings': warnings}


def verify_velocity_events(velocity_events: list) -> dict:
    """Verify velocity events data."""
    issues = []
    warnings = []

    for i, event in enumerate(velocity_events):
        # Check required fields
        required_fields = ['ticker', 'event_type']
        for field in required_fields:
            if field not in event:
                issues.append(f"Velocity event {i}: Missing required field '{field}'")

        # Check AI confidence (velocity has lower threshold)
        confidence = event.get('ai_confidence', 0.6)
        if confidence < 0.5:
            warnings.append(f"Velocity event {i} ({event.get('ticker')}): Very low AI confidence ({confidence})")

        # Check manual review flag
        if event.get('manual_review', False):
            warnings.append(f"Velocity event {i} ({event.get('ticker')}): Manual review required")

        # Check source URL
        if 'source_url' in event:
            if not verify_url(event['source_url']):
                warnings.append(f"Velocity event {i} ({event.get('ticker')}): Source URL not accessible: {event['source_url']}")

    return {'issues': issues, 'warnings': warnings}


def main():
    """Main verification function."""
    logger.info("=" * 80)
    logger.info("AI DATA VERIFICATION")
    logger.info("=" * 80)

    # Check if ai_data_output.py exists
    data_file = Path(__file__).parent / 'ai_data_output.py'

    if not data_file.exists():
        logger.error("❌ ai_data_output.py not found!")
        logger.error("Please create ai_data_output.py with AI-generated data")
        return 1

    # Import the AI-generated data
    try:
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
        return 1

    # Summary
    total_events = len(policy_events) + len(institutional_holdings) + len(insider_transactions) + len(velocity_events)
    logger.info(f"\nFound {total_events} total events:")
    logger.info(f"  - Policy events: {len(policy_events)}")
    logger.info(f"  - Institutional holdings: {len(institutional_holdings)}")
    logger.info(f"  - Insider transactions: {len(insider_transactions)}")
    logger.info(f"  - Velocity events: {len(velocity_events)}")

    if total_events == 0:
        logger.warning("\n⚠️  No events found! Did you paste the AI output?")
        return 1

    # Verify each category
    logger.info("\n" + "-" * 80)
    logger.info("VERIFYING POLICY EVENTS...")
    logger.info("-" * 80)
    policy_results = verify_policy_events(policy_events)

    logger.info("\n" + "-" * 80)
    logger.info("VERIFYING INSTITUTIONAL HOLDINGS...")
    logger.info("-" * 80)
    institutional_results = verify_institutional_holdings(institutional_holdings)

    logger.info("\n" + "-" * 80)
    logger.info("VERIFYING VELOCITY EVENTS...")
    logger.info("-" * 80)
    velocity_results = verify_velocity_events(velocity_events)

    # Collect all issues and warnings
    all_issues = []
    all_warnings = []

    for results in [policy_results, institutional_results, velocity_results]:
        all_issues.extend(results['issues'])
        all_warnings.extend(results['warnings'])

    # Print summary
    logger.info("\n" + "=" * 80)
    logger.info("VERIFICATION SUMMARY")
    logger.info("=" * 80)

    if all_issues:
        logger.error(f"\n❌ {len(all_issues)} CRITICAL ISSUES FOUND:")
        for issue in all_issues:
            logger.error(f"  - {issue}")
        logger.error("\n⛔ DO NOT IMPORT - Fix issues first!")
        return 1

    if all_warnings:
        logger.warning(f"\n⚠️  {len(all_warnings)} WARNINGS:")
        for warning in all_warnings:
            logger.warning(f"  - {warning}")
        logger.warning("\n⚠️  Review warnings before importing")
        logger.info("\nIf warnings are acceptable, proceed with import:")
        logger.info("  python ai_import.py")
        return 0

    logger.info("\n✅ All checks passed!")
    logger.info("\nProceed with import:")
    logger.info("  python ai_import.py")
    return 0


if __name__ == '__main__':
    sys.exit(main())
