# Daily Workflow - Critical Minerals Signal Generator

## System Status: ✅ OPERATIONAL

Your system successfully completed its first data collection cycle:
- ✓ Imported USGS uranium reinstatement event (UUUU +10 pts)
- ✓ Generated signals for all 18 tickers
- ✓ Database operational

---

## Your Daily 5-Minute Routine

### Morning (06:00 ET) - Primary Data Collection

**Step 1: Get Fresh Data (2-3 minutes)**
```cmd
REM View the AI prompt
type AI_DATA_COLLECTION_PROMPT.txt
```
- Copy entire prompt
- Paste into Claude/ChatGPT/Grok
- AI will search for recent policy, institutional, and velocity events

**Step 2: Save AI Output (30 seconds)**
```cmd
notepad ai_data_output.py
```
- Paste the Python code from AI
- Make sure format matches:
  - `policy_events = [...]`
  - `institutional_holdings = [...]`
  - `insider_transactions = [...]`
  - `velocity_events = [...]`
  - `verification_checksum = {...}`
- Save and close

**Step 3: Verify Data Quality (1 minute)**
```cmd
python verify_ai_data.py
```
- Check for errors (missing fields, bad dates)
- Warnings about inaccessible URLs are OK (some gov sites block scripts)
- Spot-check 2-3 source URLs manually in browser

**Step 4: Import to Database (30 seconds)**
```cmd
python ai_import.py
```
- Confirms what was imported
- Shows point values added per ticker

**Step 5: Generate Signals (1 minute)**
```cmd
python main.py --manual
```
- Calculates scores for all 18 tickers
- Generates BUY/WATCH/HOLD/AVOID signals
- Saves JSON output with timestamp
- Shows top signals and manual review items

**Total Time: ~5-7 minutes**

---

## What to Look For

### ULTRA_BUY Signals (90-110 points)
These are **immediate action** signals:
- Multiple high-value events stacked
- Likely triggered by Section 232 tariff + other events
- Portfolio will auto-add if room available

### BUY Signals (75-89 points)
Strong signals worth considering:
- Usually 2-3 significant events
- Check execution guidance (volume recommendations)
- May trigger portfolio replacement if 10+ points above current holdings

### WATCH Signals (60-74 points)
Developing situations:
- Building momentum
- Watch for additional catalysts
- May upgrade to BUY with new events

### EXIT Signals
**Critical - Immediate Review**:
- 20+ point drop in 7 days
- Something material changed (divestment failed, permit denied, etc.)
- Review manual_review_queue for low-confidence items

---

## Evening Check (21:00 ET) - Optional

Quick 2-minute check for late-breaking news:

```cmd
REM Quick data check
python main.py --collect-data

REM If new events found, regenerate signals
python main.py --manual
```

Most days will have no evening updates. This catches:
- Late-day DoD contract announcements
- After-hours ASX operational updates
- EXIM LOI releases (occasional)

---

## Weekly Review (Monday Morning)

**Check Manual Review Queue:**
```cmd
REM View items needing manual verification
python -c "import sqlite3; conn = sqlite3.connect('critical_minerals.db'); print(conn.execute('SELECT * FROM manual_review_queue WHERE resolved = 0').fetchall())"
```

**Review Velocity Events:**
- FAST-41 permit status changes (check https://cdx.fast-41.gov/project)
- ASX forced divestment deadlines
- Operational timeline updates

**Clean Up Old Data:**
```cmd
REM Check expired Section 232 investigations (180 days)
REM Archive old signal files
REM Review staleness warnings (>30 days)
```

---

## Automation Setup (Optional but Recommended)

### Windows Task Scheduler

**Task 1: Morning Data Collection Reminder**
- Trigger: Daily at 05:55 ET
- Action: Display notification "Run AI data collection"
- You still manually run the 5-minute workflow

**Task 2: Evening Check**
- Trigger: Daily at 21:00 ET
- Action: `python C:\path\to\critical_minerals\main.py --collect-data`
- Program: `C:\Users\YourName\AppData\Local\Programs\Python\Python310\python.exe`
- Start in: `C:\path\to\critical_minerals`

**Task 3: Weekly Review Reminder**
- Trigger: Monday 06:00 ET
- Action: Display notification "Review manual_review_queue"

**Setup Instructions:**
1. Open Task Scheduler (Start → Task Scheduler)
2. Create Basic Task
3. Set trigger (daily/weekly)
4. Set action (Start a Program)
5. Browse to python.exe
6. Add arguments: `main.py --collect-data`
7. Set "Start in" directory: `C:\path\to\critical_minerals`

---

## Expected Outputs

### signals_YYYYMMDD_HHMMSS.json
```json
{
  "generated_at": "2025-11-11T19:42:10-05:00",
  "tickers": [
    {
      "ticker": "UUUU",
      "company": "Energy Fuels Inc.",
      "score": 55,
      "signal": "HOLD_SIGNAL",
      "previous_score": null,
      "breakdown": {
        "policy": {"score": 10, "sources": ["USGS uranium reinstatement"]},
        "institutional": {"score": 0},
        "velocity": {"score": 0},
        "bonuses": {"score": 45}
      }
    }
  ]
}
```

### When to Act

**ULTRA_BUY (≥90)**: Review same day, consider immediate action
**BUY_SIGNAL (75-89)**: Review within 24 hours
**WATCH_SIGNAL (60-74)**: Monitor, review weekly
**HOLD_SIGNAL (40-59)**: No action needed
**AVOID_SIGNAL (20-39)**: Do not enter new positions
**EXIT_SIGNAL**: **Immediate review required** - material change occurred

---

## Troubleshooting

### "No new events found" (Zero Event)
This is normal! Many days have no material updates.

**Solution:**
```cmd
python fix_ai_output.py
python ai_import.py
python main.py --manual
```
System uses existing database data to generate signals.

### AI Returns Wrong Format (Gemini Issue)
If you see `ai_data_output = {"policy_tier_events": ...}`:

**Solution:**
Tell Gemini: "Please reformat this as separate Python lists with these exact variable names:
- policy_events = [...]
- institutional_holdings = [...]
- insider_transactions = [...]
- velocity_events = [...]
- verification_checksum = {...}

Do NOT nest them in a dictionary."

Or switch to Claude/ChatGPT which follow the format better.

### Import Failed - Missing Fields
```cmd
python verify_ai_data.py
```
Check error output, edit ai_data_output.py to add missing required fields.

### Source URL Not Accessible (Warning)
**This is OK** - many government sites block automated checks.
- Manually verify 2-3 URLs in your browser
- If AI hallucinated URL (404), remove that entry from ai_data_output.py

---

## File Management

### Keep These Files:
- `ai_data_output.py` - Overwrite daily with new AI output
- `critical_minerals.db` - Your database (grows over time)
- `signals_*.json` - Archive or delete old files (weekly cleanup)

### Don't Edit These Files:
- `ai_import.py`
- `verify_ai_data.py`
- `main.py`
- All files in `scoring/`, `signals/`, `database/` folders

### Optional: Daily Backup
```cmd
REM Backup database
copy critical_minerals.db critical_minerals_backup_%date:~-4,4%%date:~-10,2%%date:~-7,2%.db
```

---

## Current System State

**Database:**
- 1 policy event: UUUU uranium reinstatement (+10 pts)
- 0 institutional holdings
- 0 velocity events

**Top Signals (as of 2025-11-11):**
1. UUUU: 55/110 (HOLD_SIGNAL) - uranium + defense mineral bonus
2. MP: 50/110 (HOLD_SIGNAL) - defense mineral bonus only
3. LYSCF: 40/110 (HOLD_SIGNAL) - bonuses only

**Next Steps:**
- Continue daily data collection
- Watch for Section 232 investigations (auto +10, tariff +30)
- Monitor 13F filings (institutional stakes)
- Track FAST-41 permit updates (velocity events)

As more events are added, scores will increase and BUY/WATCH signals will appear.

---

## Reference

**Full Documentation:** `AI_DATA_COLLECTION_GUIDE.md`
**Troubleshooting:** `TROUBLESHOOTING_AI_OUTPUT.md`
**Quick Start:** `QUICK_START_AI_DATA.md`
**System Overview:** `README.md`

---

**Remember:** This is a **rules-based signal generator**. Signals are algorithmic outputs based on observable policy/institutional/velocity events. Always conduct your own due diligence before making investment decisions.

---

*System Status: Operational*
*Last Updated: 2025-11-11*
*Next Action: Continue daily 5-minute data collection routine*
