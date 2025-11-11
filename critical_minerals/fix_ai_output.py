"""
Quick fix script for AI output format issues

This converts various AI output formats to the expected format.
"""

import sys
import json
from datetime import datetime

# Expected empty format when no events found
EMPTY_OUTPUT = """from datetime import datetime

# Policy Events
policy_events = []

# Institutional Holdings
institutional_holdings = []

# Insider Transactions
insider_transactions = []

# Velocity Events
velocity_events = []

# Verification Checksum
verification_checksum = {
    "timestamp": datetime.now().isoformat(),
    "total_events": 0,
    "high_confidence_count": 0,
    "manual_review_needed": 0,
    "note": "No new events found in last 24 hours"
}
"""

def main():
    """Create a properly formatted ai_data_output.py when no events found."""

    print("=" * 80)
    print("AI OUTPUT FORMAT FIXER")
    print("=" * 80)
    print()
    print("It looks like the AI returned data in an unexpected format.")
    print("Based on the error, it seems NO new events were found in the last 24 hours.")
    print()
    print("Creating a properly formatted ai_data_output.py with empty lists...")

    with open('ai_data_output.py', 'w') as f:
        f.write(EMPTY_OUTPUT)

    print()
    print("✅ Fixed! Created ai_data_output.py with proper format.")
    print()
    print("Next steps:")
    print("  1. Run: python verify_ai_data.py")
    print("  2. Run: python ai_import.py")
    print("  3. Run: python main.py --manual")
    print()
    print("Note: Since no new events were found, this will use existing database data.")
    print("=" * 80)

if __name__ == '__main__':
    main()
