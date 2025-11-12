# Getting Started - Windows Setup Guide

**FOLLOW THESE EXACT STEPS - COPY AND PASTE EACH COMMAND**

---

## Step 1: Open Command Prompt

Press `Windows Key + R`, type `cmd`, press Enter

---

## Step 2: Navigate to the Project Folder

**IMPORTANT:** You need to be in the `critical_minerals` folder.

```cmd
REM Navigate to your project (adjust path if yours is different)
cd C:\Users\User\Desktop\copyingsteve\critical_minerals

REM Verify you're in the right place
dir
```

**You should see these folders:**
- `scripts`
- `docs`
- `core`
- `config`
- `tests`

**If you DON'T see these folders, you're in the wrong directory!**

### Common Issue: Double Nested Folders

If you see this:
```
C:\Users\User\Desktop\copyingsteve\copyingsteve>
```

You're in the wrong folder! Do this:
```cmd
cd critical_minerals
```

**Correct path should be:**
```
C:\Users\User\Desktop\copyingsteve\critical_minerals>
```

---

## Step 3: Activate Virtual Environment (If You Have One)

```cmd
REM If you created a virtual environment
venv\Scripts\activate

REM You should see (venv) at the start of your prompt:
REM (venv) C:\Users\User\Desktop\copyingsteve\critical_minerals>
```

---

## Step 4: Install Dependencies (First Time Only)

```cmd
python -m pip install -r config\requirements.txt
```

**Expected output:**
```
Successfully installed PyYAML-6.0 requests-2.31.0 ...
```

---

## Step 5: Initialize Database (First Time Only)

```cmd
python scripts\seed.py
```

**Expected output:**
```
INFO - Starting Day 1 seeding protocol...
INFO - Initializing database schema...
INFO - Seeding complete!
```

---

## Step 6: Create Your First AI Data File

```cmd
REM Create the file where you'll paste AI output
notepad scripts\ai_data_output.py
```

**Paste this template and save:**
```python
from datetime import datetime

policy_events = []
institutional_holdings = []
insider_transactions = []
velocity_events = []

verification_checksum = {
    "timestamp": datetime.now().isoformat(),
    "total_events": 0,
    "note": "Template - replace with AI output"
}
```

**Save and close Notepad**

---

## Step 7: View the AI Prompt

```cmd
type docs\AI_DATA_COLLECTION_PROMPT.txt
```

**What to do:**
1. Copy the ENTIRE output from the command above
2. Open Claude.ai, ChatGPT, or Grok
3. Paste the prompt
4. AI will search for recent critical minerals events
5. AI will return Python code

---

## Step 8: Paste AI Output

```cmd
REM Open the file again
notepad scripts\ai_data_output.py

REM Delete ALL contents (Ctrl+A, Delete)
REM Paste the Python code from AI
REM Save and close
```

---

## Step 9: Verify AI Data Quality

```cmd
python scripts\verify_ai_data.py
```

**Expected output:**
```
INFO - Found X policy events
INFO - Found X institutional holdings
WARNING - Source URL not accessible (this is OK for some gov sites)
✓ Verification complete
```

---

## Step 10: Import AI Data to Database

```cmd
python scripts\ai_import.py
```

**Expected output:**
```
INFO - Imported 3 policy events
INFO - Imported 1 institutional holding
✓ All data imported successfully
```

---

## Step 11: Generate Signals

```cmd
python scripts\main.py --manual
```

**Expected output:**
```
INFO - Generating signals for all tickers...
INFO - Generated 18 signals
INFO - Saved JSON output to signals_20251112_120000.json

SIGNAL SUMMARY
==============
BUY_SIGNAL: 2
  MP - 78/110
  UUUU - 75/110
WATCH_SIGNAL: 3
  LAC - 65/110
  LYSCF - 62/110
  ...
```

---

## 🎉 Success! You're Now Operational

Your database now has data and you've generated your first signals!

---

## Daily Workflow (After Setup)

**Every morning (5-7 minutes):**

### 1. Navigate to Project
```cmd
cd C:\Users\User\Desktop\copyingsteve\critical_minerals
```

### 2. Activate Virtual Environment (if using one)
```cmd
venv\Scripts\activate
```

### 3. Get AI Prompt
```cmd
type docs\AI_DATA_COLLECTION_PROMPT.txt
```

### 4. Copy to AI (Claude/ChatGPT/Grok)
- Paste entire prompt into AI
- AI searches for NEW events in last 24 hours
- AI returns Python code

### 5. Paste AI Output
```cmd
notepad scripts\ai_data_output.py
REM Delete all contents (Ctrl+A, Delete)
REM Paste AI's Python code
REM Save and close
```

### 6. Verify Data
```cmd
python scripts\verify_ai_data.py
```

### 7. Import to Database
```cmd
python scripts\ai_import.py
```

### 8. Generate Signals
```cmd
python scripts\main.py --manual
```

### 9. Check Output
```cmd
REM Find the newest signals_*.json file
dir /O-D signals_*.json

REM Open it to see results
notepad signals_20251112_120000.json
```

---

## Common Commands Reference

### View Documentation
```cmd
REM Quick start guide
type README.md

REM Daily workflow guide
type docs\DAILY_WORKFLOW.md

REM AI data collection guide
type docs\AI_DATA_COLLECTION_GUIDE.md

REM Troubleshooting
type docs\TROUBLESHOOTING_AI_OUTPUT.md
```

### Check Database Contents
```cmd
REM View all current signals
python -c "import sys; from pathlib import Path; sys.path.insert(0, str(Path.cwd())); from core.database import Database; db = Database(); db.connect(); signals = db.get_all_current_signals(); [print(f'{s[\"ticker\"]}: {s[\"score\"]}/110 ({s[\"signal\"]})') for s in signals]"

REM View events for a specific ticker (example: MP)
python -c "import sys; from pathlib import Path; sys.path.insert(0, str(Path.cwd())); from core.database import Database; db = Database(); db.connect(); events = db.get_policy_events('MP'); print(f'MP has {len(events)} policy events'); [print(f'  - {e[\"event_type\"]} on {e[\"event_date\"]}') for e in events]"
```

### View Configuration
```cmd
type config\config.yaml
```

---

## Troubleshooting

### Error: "python is not recognized"
**Solution:**
```cmd
REM Use full path to Python
C:\Users\User\AppData\Local\Programs\Python\Python310\python.exe scripts\main.py --manual

REM Or add Python to PATH and restart cmd
```

### Error: "No module named 'core'"
**Solution:** Make sure you're in the `critical_minerals` folder!
```cmd
REM Check current directory
cd

REM Should show: C:\Users\User\Desktop\copyingsteve\critical_minerals
REM If not, navigate there:
cd C:\Users\User\Desktop\copyingsteve\critical_minerals
```

### Error: "scripts\main.py: No such file or directory"
**Solution:** You're in the wrong folder!
```cmd
REM List files
dir

REM You should see: scripts, docs, core folders
REM If not, navigate to critical_minerals:
cd critical_minerals
```

### Error: "ai_import.py is not recognized"
**Solution:** You forgot the `python` prefix!
```cmd
REM WRONG:
ai_import.py

REM CORRECT:
python scripts\ai_import.py
```

### Error: "cannot import name 'policy_events' from 'ai_data_output'"
**Solution:** Check your ai_data_output.py format!

**CORRECT format:**
```python
from datetime import datetime

policy_events = [
    {"ticker": "MP", ...}
]
institutional_holdings = []
velocity_events = []
```

**WRONG format (common with Google Gemini):**
```python
ai_data_output = {
    "policy_tier_events": [...]  # ← Wrong!
}
```

See `docs\TROUBLESHOOTING_AI_OUTPUT.md` for fixes.

---

## File Locations Quick Reference

| What You Need | Where It Is | Command |
|---------------|-------------|---------|
| AI Prompt | `docs\AI_DATA_COLLECTION_PROMPT.txt` | `type docs\AI_DATA_COLLECTION_PROMPT.txt` |
| Paste AI Output Here | `scripts\ai_data_output.py` | `notepad scripts\ai_data_output.py` |
| Import Script | `scripts\ai_import.py` | `python scripts\ai_import.py` |
| Verify Script | `scripts\verify_ai_data.py` | `python scripts\verify_ai_data.py` |
| Generate Signals | `scripts\main.py` | `python scripts\main.py --manual` |
| View Results | `signals_*.json` (root) | `dir signals_*.json` |
| Configuration | `config\config.yaml` | `type config\config.yaml` |
| Daily Workflow | `docs\DAILY_WORKFLOW.md` | `type docs\DAILY_WORKFLOW.md` |

---

## Project Structure

```
C:\Users\User\Desktop\copyingsteve\critical_minerals\
│
├── 📄 critical_minerals.db        ← DATABASE (created automatically)
├── 📄 signals_*.json              ← OUTPUT FILES (created when you run main.py)
│
├── 📁 scripts\                    ← YOUR OPERATIONAL SCRIPTS
│   ├── ai_data_output.py          ← YOU PASTE AI OUTPUT HERE DAILY ⭐
│   ├── main.py                    ← RUN THIS: python scripts\main.py --manual
│   ├── ai_import.py               ← RUN THIS: python scripts\ai_import.py
│   ├── verify_ai_data.py          ← RUN THIS: python scripts\verify_ai_data.py
│   └── seed.py                    ← RUN ONCE: python scripts\seed.py
│
├── 📁 docs\                       ← DOCUMENTATION
│   ├── AI_DATA_COLLECTION_PROMPT.txt  ← COPY THIS INTO AI DAILY
│   ├── DAILY_WORKFLOW.md          ← YOUR DAILY ROUTINE GUIDE
│   └── README.md                  ← FULL SYSTEM DOCUMENTATION
│
├── 📁 config\                     ← CONFIGURATION FILES
│   ├── config.yaml                ← SYSTEM SETTINGS
│   └── requirements.txt           ← PYTHON DEPENDENCIES
│
└── 📁 core\                       ← SYSTEM CODE (DON'T EDIT)
    ├── database\
    ├── scoring\
    └── signals\
```

---

## Key Rules to Remember

1. **Always use `python` prefix when running scripts:**
   - ✅ `python scripts\main.py --manual`
   - ❌ `scripts\main.py --manual`
   - ❌ `main.py --manual`

2. **Always be in the `critical_minerals` folder:**
   - Check with: `cd`
   - Should show: `C:\Users\User\Desktop\copyingsteve\critical_minerals`

3. **Use backslashes `\` on Windows:**
   - ✅ `scripts\main.py`
   - ❌ `scripts/main.py` (this might work but use `\` for consistency)

4. **Overwrite `ai_data_output.py` daily, don't append:**
   - Delete all contents, paste fresh AI output

5. **Database accumulates automatically:**
   - You don't manage this, it happens when you run `python scripts\ai_import.py`

---

## Need Help?

1. **Can't find a file?** Run `dir` to see what's in your current folder
2. **Wrong directory?** Run `cd` to see where you are
3. **Python not found?** Use full path: `C:\Python310\python.exe`
4. **AI format wrong?** See `docs\TROUBLESHOOTING_AI_OUTPUT.md`

---

**You're ready! Start with Step 1 above and follow each step in order.**

*Last Updated: 2025-11-12*
