"""
AI Data Output Template for Critical Minerals Signal Generator

INSTRUCTIONS:
1. Copy the AI compilation prompt from AI_DATA_COLLECTION_GUIDE.md
2. Run it in Claude/ChatGPT/Grok to get real data
3. Paste the AI's Python output below (replace the empty lists)
4. Save as: ai_data_output.py
5. Run: python ai_import.py

IMPORTANT: This is a TEMPLATE. The AI should fill in real data.
"""

from datetime import datetime

# Policy Events
# Format: Section 232, DASH grants, FAST-41, USGS risk, trade talks, EXIM LOI
policy_events = [
    # Example (DELETE THIS and replace with AI output):
    # {
    #     "ticker": "MP",
    #     "event_type": "section_232_tariff",  # or section_232_investigation, dash_grant, fast41_permit, etc.
    #     "event_date": "2025-11-12",
    #     "event_value": None,  # For grants: dollar amount, for others: None
    #     "details": "Section 232 tariff of 25% on rare earth imports announced",
    #     "source_url": "https://ustr.gov/press-release/12345",
    #     "points_added": 30,
    #     "ai_confidence": 0.95,  # 0.0-1.0
    #     "manual_review": False,  # Set to True if ambiguous
    #     "expires_at": None  # For investigations: expiry date (180 days)
    # }
]

# Institutional Holdings
# Format: 13F filings, stakes >5%, QoQ changes
institutional_holdings = [
    # Example (DELETE THIS and replace with AI output):
    # {
    #     "ticker": "UUUU",
    #     "institution": "BlackRock",
    #     "stake_percent": 11.2,
    #     "dollar_value": 150000000,  # Optional
    #     "shares": 5000000,  # Optional
    #     "qoq_change": 3.2,  # Percent change from previous quarter (11.2 - 8.0 = 3.2)
    #     "filing_date": "2025-11-10",
    #     "source_type": "13f",  # or "form4", "openinsider"
    #     "source_url": "https://sec.gov/Archives/edgar/data/...",
    #     "points_added": 40,  # 30 (base) + 10 (QoQ bonus)
    #     "ai_confidence": 0.9
    # }
]

# Insider Transactions
# Format: Form 4 insider buys/sells
insider_transactions = [
    # Example (DELETE THIS and replace with AI output):
    # {
    #     "ticker": "MP",
    #     "insider_name": "John Smith, CEO",
    #     "transaction_type": "buy",  # or "sell"
    #     "transaction_date": "2025-11-11",
    #     "dollar_value": 1500000,
    #     "shares": 50000,
    #     "source_url": "https://sec.gov/cgi-bin/...",
    #     "points_added": 20,  # 20 if >= $1M, 10 if any buy
    #     "ai_confidence": 0.9
    # }
]

# Velocity Events
# Format: FAST-41, operational dates, Chinese divestments, ASX feedstock
velocity_events = [
    # Example (DELETE THIS and replace with AI output):
    # {
    #     "ticker": "LAC",
    #     "event_type": "operational_date",  # or fast41_active, chinese_divestment, asx_feedstock
    #     "event_date": "2025-11-12",
    #     "event_value": "2026-06-30",  # For operational_date: the target date
    #     "details": "Thacker Pass operational date confirmed for Q2 2026",
    #     "source_url": "https://lithiumamericas.com/news/press-release",
    #     "points_added": 10,  # 10 if 2026, 5 if 2027
    #     "ai_confidence": 0.7,  # Velocity signals have lower confidence (0.6 default)
    #     "manual_review": False
    # }
]

# Verification Checksum (AI should generate this)
verification_checksum = {
    "timestamp": datetime.now().isoformat(),
    "total_events": len(policy_events) + len(institutional_holdings) + len(insider_transactions) + len(velocity_events),
    "high_confidence_count": sum(
        1 for e in (policy_events + institutional_holdings + insider_transactions + velocity_events)
        if e.get('ai_confidence', 1.0) > 0.8
    ),
    "manual_review_needed": sum(
        1 for e in (policy_events + velocity_events)
        if e.get('manual_review', False)
    ),
    "sources_to_verify": [
        e.get('source_url') for e in (policy_events + institutional_holdings + insider_transactions + velocity_events)
        if e.get('source_url')
    ]
}

# Print summary when template is used
if __name__ == '__main__':
    print("=" * 80)
    print("AI DATA OUTPUT TEMPLATE")
    print("=" * 80)
    print(f"This is a TEMPLATE file. Do not import directly.")
    print(f"\nTo use:")
    print(f"1. Copy AI_DATA_COLLECTION_PROMPT.txt")
    print(f"2. Run it in Claude/ChatGPT to get real data")
    print(f"3. Save AI output as: ai_data_output.py")
    print(f"4. Run: python ai_import.py")
    print("=" * 80)
