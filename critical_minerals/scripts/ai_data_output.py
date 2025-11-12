"""
AI Data Output File

INSTRUCTIONS:
1. Run: type docs\AI_DATA_COLLECTION_PROMPT.txt
2. Copy the entire prompt into Claude.ai, ChatGPT, or Grok
3. The AI will return Python code with fresh events
4. DELETE ALL CONTENTS of this file (Ctrl+A, Delete)
5. PASTE the AI's Python code here
6. SAVE (Ctrl+S)
7. Run: python scripts\verify_ai_data.py
8. Run: python scripts\ai_import.py

EXAMPLE FORMAT (AI will provide this):
"""

from datetime import datetime

# Policy events (Tier 1)
policy_events = []

# Institutional holdings (Tier 2)
institutional_holdings = []

# Insider transactions (Tier 2)
insider_transactions = []

# Velocity events (Tier 3)
velocity_events = []

# Verification checksum
verification_checksum = {
    "timestamp": datetime.now().isoformat(),
    "total_events": 0,
    "high_confidence_count": 0,
    "manual_review_needed": 0,
    "note": "Template file - replace with AI output"
}
