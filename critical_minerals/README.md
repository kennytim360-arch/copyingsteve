# Critical Minerals Signal Generator v1.1

**AI-Assisted 0-110 Point Scoring System for Critical Minerals Equities**

A rules-based signal generator that scores 18 tickers across 4 tiers (Policy, Institutional, Velocity, Bonuses) to identify BUY/WATCH/HOLD/AVOID opportunities in critical minerals markets.

---

## 🚀 **NEW USER? START HERE!**

### **Windows Users - Follow These Guides:**
1. **`GETTING_STARTED.md`** - Complete step-by-step setup guide with exact commands
2. **`QUICK_COMMANDS.md`** - Copy/paste command cheat sheet for daily use

### **Quick Command (After Setup):**
```cmd
cd C:\Users\User\Desktop\copyingsteve\critical_minerals
python scripts\main.py --manual
```

**First time setup? See `GETTING_STARTED.md` for detailed walkthrough!**

---

## 📁 Project Structure

```
critical_minerals/
├── docs/                          # Documentation
│   ├── README.md                  # Complete system documentation
│   ├── DAILY_WORKFLOW.md          # Daily operations guide (START HERE)
│   ├── QUICK_START_AI_DATA.md     # 1-page quick reference
│   ├── AI_DATA_COLLECTION_GUIDE.md # Comprehensive AI workflow
│   ├── AI_DATA_COLLECTION_PROMPT.txt # Prompt for AI (copy daily)
│   └── TROUBLESHOOTING_AI_OUTPUT.md # Format troubleshooting
│
├── scripts/                       # User-facing operational scripts
│   ├── main.py                    # Main signal generator (RUN THIS)
│   ├── ai_import.py               # Import AI-generated data
│   ├── verify_ai_data.py          # Verify AI data quality
│   ├── ai_data_template.py        # Example AI output format
│   ├── fix_ai_output.py           # Fix malformed AI output
│   └── seed.py                    # Day 1 database seeding
│
├── core/                          # Core system modules (don't edit)
│   ├── database/                  # SQLite database layer
│   │   ├── __init__.py            # Database connection class
│   │   └── schema.sql             # 9-table schema definition
│   ├── scoring/                   # Scoring engines (27 files)
│   │   ├── policy.py              # Tier 1: Policy (0-30 pts)
│   │   ├── institutional.py       # Tier 2: Institutional (0-40 pts)
│   │   ├── velocity.py            # Tier 3: Velocity (0-30 pts)
│   │   └── bonuses.py             # Bonuses (0-20 pts, stackable)
│   ├── signals/                   # Signal generation
│   │   ├── generator.py           # Signal logic with staleness detection
│   │   └── portfolio.py           # Portfolio constraints
│   ├── alerts/                    # Alert system (Discord + Email)
│   │   ├── discord.py             # Discord webhooks
│   │   ├── email.py               # Email alerts
│   │   └── formatter.py           # JSON output formatting
│   └── data/                      # Data collection
│       ├── scrapers.py            # Legacy scrapers (not used)
│       └── confidence.py          # Confidence scoring
│
├── config/                        # Configuration files
│   ├── config.yaml                # System configuration (18 tickers, rules)
│   ├── .env.example               # Environment variables template
│   └── requirements.txt           # Python dependencies
│
├── tests/                         # Test suite
│   └── test_scoring.py            # Scoring engine tests
│
├── output/                        # Generated files (gitignored)
│   └── signals_YYYYMMDD_HHMMSS.json # Signal outputs
│
├── .gitignore                     # Git ignore rules
├── critical_minerals.db           # SQLite database (created on first run)
└── ai_data_output.py              # Paste AI output here daily
```

---

## 🚀 Quick Start (First Time Setup)

### 1. Install Dependencies
```cmd
REM Navigate to project directory
cd critical_minerals

REM Install Python packages
pip install -r config\requirements.txt
```

### 2. Initialize Database
```cmd
python scripts\seed.py
```

### 3. Configure Alerts (Optional)
```cmd
REM Copy environment template
copy config\.env.example .env

REM Edit .env with your Discord webhook and email settings
notepad .env
```

### 4. Run Your First Data Collection
```cmd
REM View the AI prompt
type docs\AI_DATA_COLLECTION_PROMPT.txt

REM Copy the entire prompt and paste into Claude/ChatGPT/Grok
REM The AI will search for recent events and format them

REM Paste the AI's output into ai_data_output.py
notepad ai_data_output.py

REM Verify the data
python scripts\verify_ai_data.py

REM Import to database
python scripts\ai_import.py

REM Generate signals
python scripts\main.py --manual
```

**Output:** JSON file with signals for all 18 tickers (e.g., `signals_20251112_090000.json`)

---

## 📅 Daily Usage (5-7 Minutes)

### Morning Routine (06:00 ET)
```cmd
REM 1. Get AI prompt
type docs\AI_DATA_COLLECTION_PROMPT.txt

REM 2. Copy into AI (Claude/ChatGPT/Grok) and paste output to:
notepad ai_data_output.py

REM 3. Verify data quality
python scripts\verify_ai_data.py

REM 4. Import to database
python scripts\ai_import.py

REM 5. Generate signals
python scripts\main.py --manual
```

### What to Look For
- **ULTRA_BUY (≥90 pts)**: Immediate action signals
- **BUY_SIGNAL (75-89 pts)**: Strong signals, review within 24 hours
- **WATCH_SIGNAL (60-74 pts)**: Developing situations
- **EXIT_SIGNAL**: 20+ point drop in 7 days → immediate review

**See `docs/DAILY_WORKFLOW.md` for complete daily operations guide.**

---

## 📊 Scoring System

### Total Score: 0-110 Points

| Tier | Max Points | Confidence | Description |
|------|-----------|------------|-------------|
| **Policy** (Tier 1) | 30 | 1.0 | Section 232, DASH grants, FAST-41 permits, USGS risk |
| **Institutional** (Tier 2) | 40 | 0.9 | 13F stakes, insider buying, political connections, EXIM LOI |
| **Velocity** (Tier 3) | 30 | 0.6 | Operational timelines, ASX forced divestment, FAST-41 milestones |
| **Bonuses** | 20 | 1.0 | Defense mineral status, NI-compliant resource, uranium sector |

### Signal Tiers

| Signal | Score Range | Action |
|--------|-------------|--------|
| **ULTRA_BUY** | 90-110 | Immediate action - multiple high-value events stacked |
| **BUY_SIGNAL** | 75-89 | Review within 24 hours - strong catalyst alignment |
| **WATCH_SIGNAL** | 60-74 | Monitor - building momentum |
| **HOLD_SIGNAL** | 40-59 | No action needed |
| **AVOID_SIGNAL** | 20-39 | Do not enter new positions |
| **EXIT_SIGNAL** | 20+ drop in 7 days | Immediate review - material change occurred |

### Portfolio Constraints
- **Max positions**: 5
- **Sector limits**:
  - US refiners: 1 (MP, UUUU)
  - ASX feedstock: 1 (LYSCF, VHM, ARAUF, etc.)
  - Lithium: 1 (LAC, ABAT)
  - Graphite: 1 (WWR, GPHOF)
  - Deep-sea: 1 (TMC, VAL)
- **Replacement logic**: ULTRA_BUY can replace multiple weak positions
- **ASX exit date**: 2026-10-01 (when US capacity comes online)

---

## 🎯 18 Ticker Universe

### US Refiners (2)
- **MP**: Mountain Pass rare earths (California)
- **UUUU**: Energy Fuels uranium/REE (US-based)

### ASX Feedstock (10)
- **LYSCF**: Lynas Rare Earths (Malaysia processing)
- **VHM**: Vital Metals (Canada operations)
- **ARAUF**: Arafura Resources (Nolans REE project)
- **AUKXF**: Australian Strategic Materials
- **IONRF**: Ionic Rare Earths
- **LLKKF**: Iluka Resources (mineral sands/REE)
- **AASUF**: Alpha HPA (high-purity alumina)
- **GRTCF**: Great Western Minerals
- **HREEF**: Hastings Technology Metals
- **RMCGF**: Rimfire Pacific Mining

### Other Critical Minerals (6)
- **LAC**: Lithium Americas (Thacker Pass lithium, Nevada)
- **ABAT**: Advanced Battery Technologies (lithium/graphite, China-US)
- **WWR**: Westwater Resources (graphite, Alabama)
- **GPHOF**: Graphex Group (graphite, Michigan)
- **TMC**: The Metals Company (deep-sea polymetallic nodules)
- **VAL**: Valkor Technologies (defense-grade vanadium)
- **COBAF**: Cobalt Blue Holdings (cobalt sulfate, Australia)

---

## 📖 Documentation

### **Start Here**
- **`docs/DAILY_WORKFLOW.md`** - Your daily 5-7 minute routine
- **`docs/QUICK_START_AI_DATA.md`** - 1-page quick reference

### **Detailed Guides**
- **`docs/README.md`** - Complete system documentation and specifications
- **`docs/AI_DATA_COLLECTION_GUIDE.md`** - AI-assisted workflow (comprehensive)
- **`docs/AI_DATA_COLLECTION_PROMPT.txt`** - Prompt to copy into AI daily

### **Troubleshooting**
- **`docs/TROUBLESHOOTING_AI_OUTPUT.md`** - Fix AI format issues (especially Google Gemini)

---

## ⚙️ Automation (Optional)

### Windows Task Scheduler

**Evening Check (21:00 ET)** - Catches late-breaking news
1. Open Task Scheduler
2. Create Basic Task
3. Trigger: Daily 21:00
4. Action: Start a Program
   - Program: `C:\Users\YourName\AppData\Local\Programs\Python\Python310\python.exe`
   - Arguments: `scripts\main.py --collect-data`
   - Start in: `C:\path\to\critical_minerals`

See `docs/DAILY_WORKFLOW.md` for detailed automation setup.

---

## 🧪 Testing

```cmd
REM Run scoring engine tests
python -m pytest tests\test_scoring.py -v

REM Test data collection (no scrapers, uses AI import)
python scripts\main.py --collect-data

REM Test signal generation
python scripts\main.py --manual
```

---

## 🔧 Configuration

**`config/config.yaml`** contains:
- 18 ticker definitions (ticker, company, mineral, sector)
- Signal thresholds (90, 75, 60, 40, 20 points)
- Portfolio constraints (max positions, sector limits)
- ASX exit date (2026-10-01)
- Bonus definitions (defense minerals, uranium, NI-compliant)

**`config/.env`** (optional, for alerts):
- Discord webhook URL
- Email credentials (SMTP)
- Alert preferences

---

## 📈 How It Works

### Data Flow
```
1. AI (Claude/ChatGPT/Grok)
   └─ Searches for policy, institutional, velocity events
   └─ Formats data in Python structure

2. ai_data_output.py
   └─ Paste AI output here daily

3. verify_ai_data.py
   └─ Checks URLs, dates, required fields
   └─ Flags low confidence entries

4. ai_import.py
   └─ Imports events to SQLite database
   └─ Maps event types to scoring rules

5. main.py
   └─ Calculates scores for all 18 tickers
   └─ Generates BUY/WATCH/HOLD/AVOID signals
   └─ Enforces portfolio constraints
   └─ Detects EXIT signals (20+ drop in 7 days)
   └─ Outputs JSON with signals + manual review flags

6. Output: signals_YYYYMMDD_HHMMSS.json
```

### Why AI-Assisted Data Collection?
- **Fast**: 5-7 minutes vs 2+ hours manual entry
- **Accurate**: User verifies sources (no hallucinations)
- **Real data**: AI searches actual government/corporate sources
- **No scraping**: Avoids scraper maintenance, API keys, rate limits

---

## 🚨 Important Notes

### Real Data Only
This system uses AI-assisted data collection to ensure **real, verifiable data**. The AI searches government sites (USGS, Commerce.gov, SEC), company announcements, and ASX releases. You verify sources manually.

### Manual Review Queue
Low-confidence Tier 3 (Velocity) signals are flagged for manual review. Check source URLs before acting on these signals.

### Staleness Detection
Signals older than 30 days are auto-downgraded. Fresh data collection prevents false signals.

### ASX Exit Logic
All ASX feedstock tickers (LYSCF, VHM, etc.) will be automatically exited on **2026-10-01** when US refining capacity (MP, UUUU) comes fully online.

---

## 🤝 Support

**Issues or Questions?**
- Check `docs/TROUBLESHOOTING_AI_OUTPUT.md` for AI format issues
- Review `docs/DAILY_WORKFLOW.md` for workflow questions
- Check `docs/README.md` for complete specifications

---

## 📝 License & Disclaimer

**This is a rules-based signal generator for informational purposes only.** Signals are algorithmic outputs based on observable policy/institutional/velocity events. Always conduct your own due diligence before making investment decisions.

---

## ✅ System Status

**Current State:** ✅ **FULLY OPERATIONAL**

- ✓ Database initialized
- ✓ AI-assisted data collection workflow operational
- ✓ First real event imported (USGS uranium reinstatement → UUUU +10 pts)
- ✓ Signals generated for all 18 tickers
- ✓ Windows-compatible documentation

**Next Steps:**
1. Continue daily 5-7 minute data collection routine
2. Watch for Section 232 investigations/tariffs (highest impact: 10-30 points)
3. Monitor 13F filings for institutional stakes (quarterly)
4. Track FAST-41 permit updates (https://cdx.fast-41.gov/project)

---

*Last Updated: 2025-11-12*
*Version: 1.1.0*
