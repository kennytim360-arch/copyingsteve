# Troubleshooting AI Output Formats

## Problem: "SyntaxError: unterminated string literal"

This happens when the AI (especially Google Gemini) returns data in the wrong format.

### Quick Fix

```cmd
REM Run the fix script
python fix_ai_output.py

REM Then verify and import
python verify_ai_data.py
python ai_import.py
```

---

## Common AI Output Issues

### Issue 1: Gemini Returns Dictionary Instead of Lists

**What Gemini returns:**
```python
ai_data_output = {
    "policy_tier_events": [...],
    "institutional_tier_events": [...]
}
```

**What the system expects:**
```python
from datetime import datetime

policy_events = [...]
institutional_holdings = [...]
insider_transactions = []
velocity_events = [...]
verification_checksum = {...}
```

**Solution:** Tell Gemini to use the EXACT format from the prompt, or use Claude/ChatGPT instead.

### Issue 2: AI Says "No Events Found"

If the AI reports "Zero Event" for everything, that's actually correct - no new events in last 24 hours.

**Solution:** Run the fix script:
```cmd
python fix_ai_output.py
```

This creates a properly formatted empty output file.

### Issue 3: Incomplete Strings

**Error:**
```
SyntaxError: unterminated string literal (detected at line 4)
```

**Cause:** AI didn't complete the string quote properly.

**Solution:**
1. Edit ai_data_output.py manually:
   ```cmd
   notepad ai_data_output.py
   ```
2. Or run the fix script:
   ```cmd
   python fix_ai_output.py
   ```

---

## Best Practices

### ✅ Use Claude or ChatGPT (Recommended)

Claude and ChatGPT are better at following the exact format in the prompt.

**Prompt reminder:** Always include this at the end:
```
FORMAT YOUR RESPONSE AS PYTHON CODE with these exact variable names:
- policy_events = [...]
- institutional_holdings = [...]
- insider_transactions = [...]
- velocity_events = [...]
- verification_checksum = {...}
```

### ⚠️ If Using Google Gemini

Gemini sometimes returns nested dictionaries. If this happens:

1. **Option A:** Manually reformat the output
   - Copy the data
   - Restructure into separate lists
   - Match the template format

2. **Option B:** Run the fix script (if no events found)
   ```cmd
   python fix_ai_output.py
   ```

3. **Option C:** Switch to Claude/ChatGPT for better formatting

---

## Template Reference

When no events are found, use this format:

```python
from datetime import datetime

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
```

When events ARE found, use this format:

```python
from datetime import datetime

# Policy Events
policy_events = [
    {
        "ticker": "MP",
        "event_type": "section_232_investigation",
        "event_date": "2025-11-11",
        "event_value": None,
        "details": "...",
        "source_url": "https://...",
        "points_added": 10,
        "ai_confidence": 0.95,
        "manual_review": False,
        "expires_at": None
    }
]

# Institutional Holdings
institutional_holdings = []  # Or list of holdings

# Insider Transactions
insider_transactions = []  # Or list of transactions

# Velocity Events
velocity_events = []  # Or list of events

# Verification Checksum
verification_checksum = {
    "timestamp": datetime.now().isoformat(),
    "total_events": 1,
    "high_confidence_count": 1,
    "manual_review_needed": 0
}
```

---

## Quick Commands

```cmd
REM Fix malformed output (creates empty format)
python fix_ai_output.py

REM View the template
type ai_data_template.py

REM Edit output manually
notepad ai_data_output.py

REM Verify format is correct
python verify_ai_data.py

REM Import to database
python ai_import.py
```

---

## Prevention

To avoid format issues:

1. **Use the exact prompt** from AI_DATA_COLLECTION_PROMPT.txt
2. **Prefer Claude or ChatGPT** over Gemini
3. **Copy from template** (ai_data_template.py) and modify
4. **Run verification** before importing (python verify_ai_data.py)

---

## Still Having Issues?

If the fix script doesn't work:

1. **Start fresh from template:**
   ```cmd
   copy ai_data_template.py ai_data_output.py
   notepad ai_data_output.py
   ```

2. **Manually create empty file:**
   - Open notepad ai_data_output.py
   - Paste the empty template from above
   - Save

3. **Check the template format:**
   ```cmd
   type ai_data_template.py
   ```

---

**Remember:** The system expects Python lists with specific variable names. If the AI returns anything else, it needs to be reformatted.
