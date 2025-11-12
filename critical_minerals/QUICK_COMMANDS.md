# Quick Commands Cheat Sheet

**Copy and paste these exact commands - No thinking required!**

---

## 🚀 First Time Setup (Do Once)

```cmd
REM 1. Navigate to project
cd C:\Users\User\Desktop\copyingsteve\critical_minerals

REM 2. Install dependencies
python -m pip install -r config\requirements.txt

REM 3. Initialize database
python scripts\seed.py

REM 4. Create AI output file
notepad scripts\ai_data_output.py
```

Paste this into Notepad and save:
```python
from datetime import datetime
policy_events = []
institutional_holdings = []
insider_transactions = []
velocity_events = []
verification_checksum = {"timestamp": datetime.now().isoformat(), "total_events": 0}
```

**Done! Now go to Daily Workflow below.**

---

## ⏰ Daily Workflow (5-7 Minutes)

### Copy These Commands in Order:

```cmd
REM ========================================
REM STEP 1: Navigate to project folder
REM ========================================
cd C:\Users\User\Desktop\copyingsteve\critical_minerals


REM ========================================
REM STEP 2: Get AI prompt
REM ========================================
type docs\AI_DATA_COLLECTION_PROMPT.txt


REM ========================================
REM STEP 3: Copy output above, paste into AI
REM (Claude.ai, ChatGPT, or Grok)
REM AI will return Python code
REM ========================================


REM ========================================
REM STEP 4: Open file to paste AI output
REM ========================================
notepad scripts\ai_data_output.py

REM In Notepad:
REM - Press Ctrl+A (select all)
REM - Press Delete (delete everything)
REM - Paste AI's Python code
REM - Press Ctrl+S (save)
REM - Close Notepad


REM ========================================
REM STEP 5: Verify AI data quality
REM ========================================
python scripts\verify_ai_data.py


REM ========================================
REM STEP 6: Import to database
REM ========================================
python scripts\ai_import.py


REM ========================================
REM STEP 7: Generate signals
REM ========================================
python scripts\main.py --manual


REM ========================================
REM STEP 8: View results
REM ========================================
dir /O-D signals_*.json
notepad signals_20251112_120000.json
```

**Done! Takes 5-7 minutes total.**

---

## 📖 View Documentation

```cmd
REM Getting started guide (first time users)
type GETTING_STARTED.md

REM Daily workflow detailed guide
type docs\DAILY_WORKFLOW.md

REM Full system documentation
type docs\README.md

REM Troubleshooting AI format issues
type docs\TROUBLESHOOTING_AI_OUTPUT.md
```

---

## 🔍 Check Database

```cmd
REM View all current signals
python -c "import sys; from pathlib import Path; sys.path.insert(0, str(Path.cwd())); from core.database import Database; db = Database(); db.connect(); signals = db.get_all_current_signals(); [print(f'{s[\"ticker\"]}: {s[\"score\"]}/110 ({s[\"signal\"]})') for s in signals]"

REM View events for MP ticker
python -c "import sys; from pathlib import Path; sys.path.insert(0, str(Path.cwd())); from core.database import Database; db = Database(); db.connect(); events = db.get_policy_events('MP'); [print(f'  - {e[\"event_type\"]} on {e[\"event_date\"]}') for e in events]"

REM View events for UUUU ticker
python -c "import sys; from pathlib import Path; sys.path.insert(0, str(Path.cwd())); from core.database import Database; db = Database(); db.connect(); events = db.get_policy_events('UUUU'); [print(f'  - {e[\"event_type\"]} on {e[\"event_date\"]}') for e in events]"
```

---

## 🚨 Common Errors & Fixes

### "python is not recognized"
```cmd
REM Use full path instead
C:\Users\User\AppData\Local\Programs\Python\Python310\python.exe scripts\main.py --manual
```

### "cannot find the path specified"
```cmd
REM You're in the wrong folder! Check where you are:
cd

REM Navigate to correct folder:
cd C:\Users\User\Desktop\copyingsteve\critical_minerals
```

### "ai_import.py is not recognized"
```cmd
REM You forgot 'python' and 'scripts\'!

REM WRONG:
ai_import.py

REM CORRECT:
python scripts\ai_import.py
```

### "No module named 'core'"
```cmd
REM Check you're in critical_minerals folder:
cd

REM Should show: C:\...\critical_minerals
REM If not, navigate there:
cd C:\Users\User\Desktop\copyingsteve\critical_minerals
```

---

## 📁 File Locations

| File | Location | What It's For |
|------|----------|---------------|
| AI Prompt | `docs\AI_DATA_COLLECTION_PROMPT.txt` | Copy into AI daily |
| Paste AI Output | `scripts\ai_data_output.py` | Paste AI's Python code here |
| Import Script | `scripts\ai_import.py` | Adds data to database |
| Signal Generator | `scripts\main.py` | Creates buy/sell signals |
| Results | `signals_*.json` | Your signal outputs |
| Config | `config\config.yaml` | System settings |

---

## 💡 Pro Tips

1. **Create a batch file for daily workflow:**
   ```cmd
   notepad daily.bat
   ```

   Paste this:
   ```batch
   @echo off
   cd C:\Users\User\Desktop\copyingsteve\critical_minerals
   echo Step 1: Showing AI prompt...
   type docs\AI_DATA_COLLECTION_PROMPT.txt
   echo.
   echo Step 2: Copy the text above and paste into AI
   echo Step 3: Press any key when you have AI output ready...
   pause
   notepad scripts\ai_data_output.py
   echo.
   echo Step 4: Verifying data...
   python scripts\verify_ai_data.py
   echo.
   echo Step 5: Importing to database...
   python scripts\ai_import.py
   echo.
   echo Step 6: Generating signals...
   python scripts\main.py --manual
   echo.
   echo Done! Check signals_*.json for results
   pause
   ```

   Save and run: `daily.bat` each morning!

2. **Bookmark Claude.ai or ChatGPT** for quick access

3. **Set a daily reminder** for 06:00 ET to run the workflow

4. **Keep a signals folder** to archive old outputs:
   ```cmd
   mkdir archive
   move signals_20251111*.json archive\
   ```

---

**Need more help? See `GETTING_STARTED.md` for detailed walkthrough!**

*Last Updated: 2025-11-12*
