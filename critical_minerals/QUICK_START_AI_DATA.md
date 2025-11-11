# Quick Start: AI-Assisted Data Collection

## Daily 5-Minute Routine

### 1. Get the Prompt
```cmd
type AI_DATA_COLLECTION_PROMPT.txt
```

### 2. Run in AI (Claude/ChatGPT/Grok)
- Copy the entire prompt
- Paste into AI chat
- AI will search and format data for you

### 3. Save AI Output
```cmd
notepad ai_data_output.py
```
- Paste the Python code from AI
- Save (File → Save or Ctrl+S)

### 4. Verify Data
```cmd
python verify_ai_data.py
```
- ✅ Checks URLs are accessible
- ✅ Validates data format
- ✅ Flags low confidence entries

### 5. Import to Database
```cmd
python ai_import.py
```
- Imports policy events
- Imports institutional holdings
- Imports velocity events

### 6. Generate Signals
```cmd
python main.py --manual
```
- Calculates scores (0-110 points)
- Generates BUY/WATCH/HOLD signals
- Sends alerts if configured

## Files You Need to Know

| File | What It Is | Do You Edit? |
|------|------------|--------------|
| `AI_DATA_COLLECTION_PROMPT.txt` | Prompt to copy into AI | No |
| `ai_data_output.py` | AI's Python output | Yes (paste AI response) |
| `verify_ai_data.py` | Verification script | No (just run it) |
| `ai_import.py` | Import script | No (just run it) |

## Complete Guide

See **AI_DATA_COLLECTION_GUIDE.md** for:
- Detailed workflow explanation
- Data source checklist
- Quality assurance procedures
- Troubleshooting tips

## Key Points

✅ **AI is your data formatter, not your data source**
- You (or AI search) find the data
- You verify it's accurate
- AI formats it perfectly for the database

✅ **No hallucinations**
- Verification script checks all URLs
- You spot-check 2-3 sources manually
- Low-confidence entries are flagged

✅ **5-7 minutes daily**
- vs. 2+ hours of manual data entry
- vs. 40+ hours building scrapers

## Next Steps

1. Read AI_DATA_COLLECTION_GUIDE.md (10 minutes)
2. Run your first collection (follow steps above)
3. Verify the imported data looks correct
4. Set up Windows Task Scheduler for daily automation

---

**Time Investment:**
- Setup: 10 minutes reading guide
- Daily: 5-7 minutes data collection
- Result: Production-ready signal generator with real data

**Windows Paths:**
- Use full paths in Task Scheduler: `C:\path\to\critical_minerals`
- Python path: Usually `C:\Users\YourName\AppData\Local\Programs\Python\Python310\python.exe`
