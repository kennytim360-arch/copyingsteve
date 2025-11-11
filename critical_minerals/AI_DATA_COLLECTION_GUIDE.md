# AI-Assisted Data Collection Guide
## Critical Minerals Signal Generator

**Problem**: Building complex web scrapers is time-consuming and fragile.

**Solution**: Use AI (Claude/ChatGPT/Grok) as your data compilation layer. You search, AI structures.

**Time Savings**: 2+ hours of manual data entry → **5-7 minutes with AI assistance**

---

## Quick Start (5-Minute Daily Routine)

### Step 1: Run the AI Prompt (2-3 minutes)

```cmd
REM Open the prompt file
type AI_DATA_COLLECTION_PROMPT.txt
```

Copy the entire prompt and paste it into Claude/ChatGPT/Grok. The AI will search for recent events and format the data.

### Step 2: Save AI Output (30 seconds)

```cmd
REM Create ai_data_output.py with the AI's response
notepad ai_data_output.py
```
- Paste the Python code the AI generated
- Save (File → Save or Ctrl+S)

### Step 3: Verify AI Data (1 minute)

```cmd
REM Check for issues before importing
python verify_ai_data.py
```

This will:
- ✅ Verify all source URLs are accessible
- ✅ Check date formats
- ✅ Validate data completeness
- ✅ Flag low-confidence entries
- ✅ Identify manual review requirements

### Step 4: Import into Database (30 seconds)

```cmd
REM Import the verified data
python ai_import.py
```

This imports all events into the database.

### Step 5: Generate Signals (30 seconds)

```cmd
REM Run the signal generator
python main.py --manual
```

**Total time: ~5-7 minutes vs. 2+ hours of manual work**

---

## Detailed Workflow

### Understanding the AI's Role

The AI acts as your **data compilation and structuring layer**, not the data source. Here's the division of labor:

| Task | Who Does It | Why |
|------|-------------|-----|
| **Finding data sources** | You or AI (search) | AI can search web, you verify |
| **Reading source documents** | You or AI | You verify accuracy |
| **Structuring data** | AI | AI formats perfectly for database |
| **Verifying data** | You | Critical for accuracy |
| **Importing to database** | Automated script | No manual SQL needed |

### Daily Data Collection Sources

#### 1. Policy Tier (Confidence: 1.0)

**Sources to check:**
- **White House**: https://www.whitehouse.gov/briefing-room/presidential-actions/
  - Look for: Executive orders mentioning "critical minerals", "Section 232"
- **USTR**: https://ustr.gov/about-us/policy-offices/press-office/press-releases
  - Look for: Tariff announcements, trade actions on minerals
- **Defense.gov**: https://www.defense.gov/News/Contracts/
  - Look for: Contracts to the 18 ticker companies
- **EXIM Bank**: https://www.exim.gov/news
  - Look for: Letters of Interest (LOI) >$100M
- **USGS**: https://www.usgs.gov/news/national-news-release
  - Look for: Critical minerals supply risk assessments

**What to copy-paste into AI prompt:**
- Headline + first paragraph of relevant press releases
- Contract announcement text with dollar amounts
- Executive order titles and summaries

#### 2. Institutional Tier (Confidence: 0.9)

**Sources to check:**
- **SEC EDGAR 13F**: https://www.sec.gov/edgar/searchedgar/13f
  - Search for each ticker (e.g., "MP Materials 13F")
  - Look for: Stakes >5%, new institutional holders
- **SEC Form 4**: https://www.sec.gov/cgi-bin/browse-edgar?action=getcompany&type=4
  - Look for: Insider buys >$1M
- **OpenInsider**: http://openinsider.com
  - Quick way to see recent insider transactions

**What to copy-paste into AI prompt:**
- Institution name + stake percentage + filing date
- Insider name + transaction type + dollar amount
- Compare to previous quarter for QoQ calculation

#### 3. Velocity Tier (Confidence: 0.6)

**Sources to check:**
- **FAST-41 Dashboard**: https://cdx.fast-41.gov/project
  - Look for: Permit status changes for the 18 companies
  - Note: This requires manual review due to complexity
- **ASX Announcements**: https://www.asx.com.au/asx/statistics/announcements.do
  - Search for ASX tickers (LYSCF = Lynas, VHM, etc.)
  - Look for: Forced divestments, operational updates
- **Company Press Releases**: Check each company's investor relations page
  - Look for: Operational timeline updates, production start dates

**What to copy-paste into AI prompt:**
- Permit status updates from FAST-41
- ASX announcement titles + key dates
- Operational timeline quotes from press releases

---

## AI Prompt Structure

The prompt file (`AI_DATA_COLLECTION_PROMPT.txt`) includes:

1. **Context**: What you're building (signal generator)
2. **Ticker list**: All 18 companies to track
3. **Search instructions**: Where to look for each data tier
4. **Output format**: Python code ready to import
5. **Validation rules**: Confidence scoring, manual review flags
6. **Verification checklist**: URL verification, date validation

### Example AI Output

```python
from datetime import datetime

# Policy Events
policy_events = [
    {
        "ticker": "MP",
        "event_type": "section_232_investigation",
        "event_date": "2025-11-12",
        "event_value": None,
        "details": "Commerce Dept launches Section 232 investigation into rare earth imports",
        "source_url": "https://www.commerce.gov/news/press-releases/2025/11/...",
        "points_added": 10,
        "ai_confidence": 0.95,
        "manual_review": False,
        "expires_at": "2026-05-11"  # 180 days from 2025-11-12
    }
]

# Institutional Holdings
institutional_holdings = [
    {
        "ticker": "UUUU",
        "institution": "BlackRock",
        "stake_percent": 11.2,
        "dollar_value": 150000000,
        "shares": 5000000,
        "qoq_change": 3.2,  # 11.2% (current) - 8.0% (Q2 2025) = +3.2%
        "filing_date": "2025-11-10",
        "source_type": "13f",
        "source_url": "https://sec.gov/Archives/edgar/data/...",
        "points_added": 40,  # 30 (stake >=10%) + 10 (QoQ >2%)
        "ai_confidence": 0.9
    }
]

# Velocity Events
velocity_events = [
    {
        "ticker": "LAC",
        "event_type": "operational_date",
        "event_date": "2025-11-12",
        "event_value": "2026-06-30",
        "details": "Thacker Pass lithium production target: Q2 2026",
        "source_url": "https://lithiumamericas.com/news/...",
        "points_added": 10,
        "ai_confidence": 0.7,
        "manual_review": False
    }
]

insider_transactions = []  # No insider buys today

verification_checksum = {
    "timestamp": "2025-11-12T06:30:00",
    "total_events": 3,
    "high_confidence_count": 3,
    "manual_review_needed": 0
}
```

---

## Handling AI Limitations

### Problem 1: AI Can't Access Real-Time Data

**Solution**: You do the searching, AI does the structuring

**Workflow:**
1. Open SEC EDGAR, search for "UUUU 13F BlackRock"
2. Find: "BlackRock holds 11.2% as of Nov 10, 2025"
3. Paste into AI prompt: "BlackRock filed 13F showing 11.2% stake in UUUU on 2025-11-10, up from 8.0% in Q2 2025"
4. AI formats it correctly with QoQ calculation

### Problem 2: AI Might Hallucinate Data

**Solution**: Use `verify_ai_data.py` and check source URLs

**Verification checklist:**
```cmd
REM Run verification
python verify_ai_data.py

REM Spot-check 2-3 source URLs manually
REM Click the URLs and verify the data matches
```

**Red flags:**
- `ai_confidence` < 0.8 → Verify manually
- `manual_review: True` → Check original source
- URL returns 404 → AI hallucinated, reject this entry

### Problem 3: Paywalled Content

**Solution**: Copy-paste the relevant paragraph

If you have access to paywalled content (Bloomberg Terminal, etc.):

```
PASTE THIS INTO PROMPT:
"I have this paywalled Bloomberg article:
[Copy relevant paragraph about institutional stake]
Please extract the 13F data and format it."
```

AI will parse your pasted text and structure it correctly.

---

## Quality Assurance

### Before Importing Data

1. **Run verification script:**
   ```cmd
   python verify_ai_data.py
   ```

2. **Check for critical issues:**
   - Missing required fields → Fix in `ai_data_output.py`
   - Invalid date formats → Correct to YYYY-MM-DD
   - Impossible values (e.g., 150% stake) → Remove entry

3. **Review warnings:**
   - Low confidence → Verify source URL manually
   - Manual review flag → Check FAST-41 dashboard yourself
   - URL not accessible → Try different URL or mark for manual entry

### After Importing Data

1. **Check what was imported using Python:**
   ```cmd
   REM Open Python and check database
   python -c "import sqlite3; conn = sqlite3.connect('critical_minerals.db'); print(conn.execute('SELECT * FROM policy_events').fetchall())"
   ```

2. **Generate signals and review:**
   ```cmd
   python main.py --manual

   REM Check top signals make sense
   REM Review score breakdowns
   REM Verify source quotes are accurate
   ```

---

## Advanced: Incremental Updates

Instead of searching all sources daily, focus on **what changed**:

```
MODIFIED PROMPT:
"Here are yesterday's events: [paste previous day's output]
Only report NEW events since yesterday, not duplicates."
```

This reduces AI workload and focuses on deltas.

---

## Troubleshooting

### Issue: "ai_data_output.py not found"

**Solution:**
```cmd
REM Create the file from template
copy ai_data_template.py ai_data_output.py
REM Edit with AI's output
notepad ai_data_output.py
```

### Issue: "Import failed - missing fields"

**Solution:**
```cmd
REM Check what fields are missing
python verify_ai_data.py

REM Edit ai_data_output.py and add missing fields
notepad ai_data_output.py
```

### Issue: "Source URL not accessible"

**Possible causes:**
- AI hallucinated the URL → Find real source or remove entry
- Paywall → You need subscription access
- Typo in URL → Correct it manually

### Issue: "QoQ calculation seems wrong"

**Solution:**
```cmd
REM Check previous quarter's data using Python
python -c "import sqlite3; conn = sqlite3.connect('critical_minerals.db'); print(conn.execute('SELECT * FROM institutional_holdings WHERE ticker=\"UUUU\" ORDER BY filing_date DESC LIMIT 2').fetchall())"

REM Verify the calculation manually
REM If wrong, edit ai_data_output.py before importing
notepad ai_data_output.py
```

---

## File Reference

| File | Purpose | You Edit? |
|------|---------|-----------|
| `AI_DATA_COLLECTION_PROMPT.txt` | Prompt to copy into AI | No |
| `ai_data_template.py` | Template showing data structure | No |
| `ai_data_output.py` | **Your daily output from AI** | **Yes** |
| `verify_ai_data.py` | Verification script | No |
| `ai_import.py` | Import script | No |

---

## Daily Checklist

**Every morning (06:00 ET):**

- [ ] Open `AI_DATA_COLLECTION_PROMPT.txt` (type AI_DATA_COLLECTION_PROMPT.txt)
- [ ] Copy prompt into Claude/ChatGPT/Grok
- [ ] Save AI output to `ai_data_output.py` (notepad ai_data_output.py)
- [ ] Run: `python verify_ai_data.py`
- [ ] Review warnings, spot-check 2-3 URLs
- [ ] Run: `python ai_import.py`
- [ ] Run: `python main.py --manual`
- [ ] Check alerts (Discord/Email)
- [ ] Optional: Archive today's file for reference

**Time: 5-7 minutes**

---

## Summary

**Traditional approach**: Build scrapers, handle API rate limits, parse HTML, deal with website changes
**Time**: 40+ hours development + 2 hours/day maintenance

**AI-assisted approach**: You search → AI structures → Script imports
**Time**: 5-7 minutes/day

**The AI is not the data source** - it's the data **formatter**. You (or the AI's web search) find the data, you verify it, AI formats it perfectly for the database.

**This is the optimal workaround for production use.**

---

## Next Steps

1. **Read this guide** ✓
2. **Test with sample data**:
   ```cmd
   REM Use the template to understand the format
   type ai_data_template.py
   ```
3. **Run your first collection**:
   - Open `AI_DATA_COLLECTION_PROMPT.txt` (type AI_DATA_COLLECTION_PROMPT.txt)
   - Run it in Claude/ChatGPT
   - Save output to `ai_data_output.py` (notepad ai_data_output.py)
   - Run `python verify_ai_data.py`
   - Run `python ai_import.py`
4. **Generate signals**:
   ```cmd
   python main.py --manual
   ```
5. **Automate** (optional):
   - Set up Windows Task Scheduler (see README.md)
   - Create daily tasks for 06:00 ET and 21:00 ET

---

**Questions?** Check the README.md or review the verification script output for detailed error messages.
