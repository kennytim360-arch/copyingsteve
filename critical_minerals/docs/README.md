# Critical Minerals Signal Generator

**Version 1.1 | Production-Ready**

A rules-based signal generator that scores 18 critical mineral companies (0-110 points) across three data tiers to generate BUY/WATCH/HOLD/AVOID/EXIT signals based on geopolitical policy shifts, institutional conviction, and supply chain velocity.

## Core Thesis

Profit from Western realignment of critical mineral supply chains to counter China's 80-90%+ dominance in strategic minerals (rare earths, lithium, cobalt, tungsten, graphite).

## Features

- **Multi-Tier Scoring System**: Policy (30pts) + Institutional (40pts) + Velocity (30pts) + Bonuses (20pts) = 0-110 total
- **18 Ticker Universe**: Core, contenders, speculative, and ASX feedstock suppliers
- **Real-Time Alerts**: Discord/Email notifications for urgent signals
- **Portfolio Management**: Max 5 positions with sector concentration limits
- **Staleness Detection**: Auto-downgrade signals older than 30 days
- **ASX Exit Logic**: Automatic exit for ASX tickers when US capacity comes online (2026-10-01)
- **Day 1 Seeding**: Backfill 30 days of history to prevent false EXIT signals

## System Architecture

### Ticker Universe (18 Total)

```python
TICKER_UNIVERSE = {
    "core": ["MP", "UUUU", "LAC", "ABAT"],
    "contenders": ["UURAF", "WWR", "TLOFF", "IPX", "GPHOF"],
    "speculative": ["TMC", "VAL"],
    "asx_feedstock": ["LYSCF", "VHM", "ARAUF", "NTMVF", "ILKAF",
                      "COBAF", "ASMMF", "LYS", "ARAAF"]
}
```

### Data Pipeline (Three Tiers)

1. **Tier 1: Policy Signals** (Confidence: 1.0, Daily 06:00 ET)
   - White House RSS, USTR, DoD Contracts, EXIM Bank, USGS

2. **Tier 2: Institutional Signals** (Confidence: 0.9, Daily 21:00 ET)
   - SEC 13F filings, Form 4, OpenInsider

3. **Tier 3: Velocity Signals** (Confidence: 0.6, Weekly Monday 06:00 ET)
   - FAST-41 dashboard, ASX announcements

## Installation

### Prerequisites

- Python 3.10+
- Windows 10 or later

### Setup

1. **Navigate to project folder**:
```cmd
cd critical_minerals
```

2. **Install dependencies**:
```cmd
pip install -r requirements.txt
```

3. **Configure environment variables**:
```cmd
REM Copy the example file
copy .env.example .env

REM Edit .env with your settings (opens in Notepad)
notepad .env
```

Edit the `.env` file with your settings:
```
# Discord webhook (optional)
DISCORD_WEBHOOK_URL=https://discord.com/api/webhooks/YOUR_WEBHOOK_URL

# Email configuration (optional)
SMTP_SERVER=smtp.gmail.com
SMTP_PORT=587
SMTP_USERNAME=your_email@gmail.com
SMTP_PASSWORD=your_app_password
EMAIL_FROM=your_email@gmail.com
EMAIL_TO=recipient@example.com
```

4. **Initialize database**:
```cmd
python -c "from database import init_database; init_database()"
```

5. **Seed initial data** (Day 1 protocol):
```cmd
REM Seed with sample data for testing
python seed.py --sample-data

REM Or seed with current date
python seed.py
```

## Data Collection

### ⚡ AI-Assisted Data Collection (Recommended)

**The system does NOT automatically scrape live data.** Instead, we use a streamlined AI-assisted workflow that takes **5-7 minutes daily** vs. 2+ hours of manual data entry.

**Quick Start:**
1. Copy the prompt from `AI_DATA_COLLECTION_PROMPT.txt`
2. Run it in Claude/ChatGPT/Grok (AI searches and formats data)
3. Save AI output to `ai_data_output.py`
4. Run: `python verify_ai_data.py` (verify data quality)
5. Run: `python ai_import.py` (import to database)
6. Run: `python main.py --manual` (generate signals)

**📖 See [AI_DATA_COLLECTION_GUIDE.md](AI_DATA_COLLECTION_GUIDE.md) for complete instructions**

**Why AI-assisted?**
- ✅ AI structures data perfectly for the database
- ✅ You verify sources (no hallucinations)
- ✅ No complex scrapers to maintain
- ✅ Works with paywalled content (you copy-paste)
- ✅ 5-7 minutes daily vs. 2+ hours manual entry

**The AI is your data compilation layer, not your data source.**

### Manual Data Entry (Alternative)

If you prefer not to use AI, you can manually enter data:

```python
from database import Database

with Database() as db:
    # Add policy event
    db.save_policy_event(
        ticker='MP',
        event_type='section_232_tariff',
        event_date='2025-11-12',
        source_url='https://ustr.gov/...',
        source_quote='25% tariff on rare earth imports'
    )

    # Add institutional holding
    db.save_institutional_holding(
        ticker='UUUU',
        filing_date='2025-11-10',
        institution='BlackRock',
        stake_percent=11.2,
        source_type='13f'
    )
```

## Usage

### Manual Execution

Generate signals on-demand:
```cmd
python main.py --manual
```

### Scheduled Execution

#### Daily Morning Routine (06:00 ET)
```cmd
python main.py --daily-morning
```
- Collects policy and velocity data
- Generates signals for all 18 tickers
- Sends urgent alerts (ULTRA_BUY, EXIT)
- Sends high-priority alerts (top 3 BUY/WATCH)
- Outputs JSON file

#### Daily Evening Routine (21:00 ET)
```cmd
python main.py --daily-evening
```
- Collects institutional data
- Updates signals if significant changes

#### Data Collection Only
```cmd
python main.py --collect-data
```

### Windows Task Scheduler

Create scheduled tasks for automatic execution:

**Daily Morning Task (06:00 ET)**:
1. Open Task Scheduler (Win + R, type `taskschd.msc`)
2. Create Basic Task → Name: "Critical Minerals Morning"
3. Trigger: Daily at 06:00 AM
4. Action: Start a program
   - Program: `python`
   - Arguments: `main.py --daily-morning`
   - Start in: `C:\path\to\critical_minerals`

**Daily Evening Task (21:00 ET)**:
1. Create Basic Task → Name: "Critical Minerals Evening"
2. Trigger: Daily at 09:00 PM
3. Action: Start a program
   - Program: `python`
   - Arguments: `main.py --daily-evening`
   - Start in: `C:\path\to\critical_minerals`

## Scoring System

### Signal Thresholds

| Score | Signal | Action | Position Size |
|-------|--------|--------|---------------|
| 90-110 | `ULTRA_BUY` | Enter immediately | Max (25% portfolio) |
| 75-89 | `BUY_SIGNAL` | Enter if slot available | Standard (15-20%) |
| 60-74 | `WATCH_SIGNAL` | Monitor daily | None |
| 40-59 | `HOLD_SIGNAL` | Hold existing only | Reduce if trending down |
| 20-39 | `AVOID_SIGNAL` | Do not enter | None |
| 0-19 | `STRONG_AVOID` | Actively avoid | None |
| >70→<50 | `EXIT_SIGNAL` | Close immediately | Liquidate |

### Scoring Breakdown

**Tier 1: Policy (0-30 points)**
- Section 232 tariff: +30
- Section 232 investigation: +10
- DASH grant ≥$50M: +30
- DASH grant <$50M: +20
- FAST-41 permit: +20
- FAST-41 draft EIS: +10
- USGS high risk: +10
- Trade talks (ASX): -20

**Tier 2: Institutional (0-40 points)** *(max of 4 pathways)*
- Pathway 1: Stakes (≥10%: 30pts, +10 QoQ bonus)
- Pathway 2: Insider buying (≥$1M: 20pts)
- Pathway 3: Political connections (adviser: 20pts)
- Pathway 4: EXIM LOI (≥$500M: 30pts)

**Tier 3: Velocity (0-30 points)**
- FAST-41 active: +10
- Chinese divestment: +10
- Operational by 2026: +10
- ASX feedstock: +10

**Bonuses (0-20 points, stackable)**
- Defense minerals: +10
- Supply moat (monopoly): +10
- Supply moat (unique): +5

## Portfolio Constraints

### Max Positions: 5

### Sector Limits:
- `us_refiner`: 1 (MP or UUUU)
- `asx_feedstock`: 1 (Lynas, VHM, Arafura, etc.)
- `lithium`: 1 (LAC or ABAT)
- `graphite`: 1 (WWR or GPHOF)
- `deepsea`: 1 (TMC or VAL)
- `uranium`: 1 (UUUU only)

### Replacement Logic:
- **ULTRA_BUY** (≥90): Can replace multiple weak positions
- **Standard BUY**: Must beat lowest by 10+ points
- **Portfolio full**: Suggest replacements or AVOID

## Alert System

### URGENT Alerts (Real-Time)
- Triggers: Score ≥90 (ULTRA_BUY) or EXIT_SIGNAL
- Channels: Discord + Email
- Digest mode: >2 alerts in one day

### HIGH Alerts (Daily 06:00 ET)
- Top 3 BUY/WATCH signals
- Channels: Discord + Email

### LOW Alerts (Weekly Monday 06:00 ET)
- Full digest of all 18 tickers
- Channels: Discord + Email

## Database Schema

SQLite database with tables:
- `score_history`: Historical scores and signals
- `current_signals`: Latest signal per ticker
- `policy_events`: Section 232, DASH grants, FAST-41
- `institutional_holdings`: 13F, Form 4 data
- `insider_transactions`: Insider buy/sell activity
- `velocity_events`: FAST-41 pipeline, operational dates
- `manual_review_queue`: Low-confidence signals

## Testing

Run the test suite:
```bash
python -m pytest tests/test_scoring.py -v
```

Or using unittest:
```bash
python tests/test_scoring.py
```

## Output Formats

### JSON Output (Daily 06:00 ET)
```json
[
  {
    "ticker": "MP",
    "generated_at": "2025-11-11T06:00:00",
    "score": 95,
    "signal": "ULTRA_BUY",
    "policy_score": 30,
    "institutional_score": 40,
    "velocity_score": 15,
    "bonus_score": 10,
    "reason": "Exceptional policy, institutional, and velocity alignment",
    "risk_flags": [],
    "source_quotes": [
      "Section 232 tariff active (2025-10-01)",
      "BlackRock 10% stake (2025-10-15)",
      "FAST-41 permit approved (2025-09-01)"
    ],
    "execution_guidance": "Use limit orders, avoid market orders"
  }
]
```

## Project Structure

```
critical_minerals/
├── config.yaml                 # System configuration
├── database/
│   ├── __init__.py             # Database connection layer
│   └── schema.sql              # SQLite schema
├── data/
│   ├── __init__.py
│   ├── scrapers.py             # RSS, SEC, ASX scrapers
│   └── confidence.py           # Confidence scoring logic
├── scoring/
│   ├── __init__.py
│   ├── policy.py               # Tier 1 scoring (0-30 pts)
│   ├── institutional.py        # Tier 2 scoring (0-40 pts)
│   ├── velocity.py             # Tier 3 scoring (0-30 pts)
│   └── bonuses.py              # Defense/moat bonuses (0-20 pts)
├── signals/
│   ├── __init__.py
│   ├── generator.py            # Signal logic + thresholds
│   └── portfolio.py            # Constraint enforcement
├── alerts/
│   ├── __init__.py
│   ├── discord.py              # Discord webhook
│   ├── email.py                # Email digest
│   └── formatter.py            # Payload formatting
├── main.py                     # Main scheduler
├── seed.py                     # Day 1 seeding protocol
├── tests/
│   └── test_scoring.py         # Test suite
└── README.md                   # This file
```

## Operational Notes

### Manual Review Queue
- Velocity signals (confidence < 0.7) require manual verification
- Signals auto-downgraded to WATCH until reviewed
- Check `manual_review_queue` table regularly

### Data Collection
- **Policy sources**: Most require manual parsing (complex web pages)
- **Institutional sources**: Partially automated (SEC EDGAR API)
- **Velocity sources**: Require domain expertise (FAST-41 dashboard)
- **Recommendation**: Supplement automated scraping with manual data entry

### Staleness Warnings
- **7 days**: Warning flag added
- **30 days**: Auto-downgrade one tier
- Re-verify all data sources regularly

### ASX Exit Timeline
- **Warning starts**: 2026-07-01 (3 months before exit)
- **Hard exit date**: 2026-10-01 (all ASX tickers → EXIT_SIGNAL)
- **Reason**: US refining capacity online, interim supply no longer needed

## Troubleshooting

### Database Issues
```cmd
REM Reset database
del critical_minerals.db
python -c "from database import init_database; init_database()"
python seed.py --sample-data
```

### Alert Not Sending
```cmd
REM Check environment variables (open .env file)
notepad .env

REM Test Discord webhook using PowerShell
powershell -Command "Invoke-RestMethod -Uri $env:DISCORD_WEBHOOK_URL -Method Post -ContentType 'application/json' -Body '{\"content\": \"Test message\"}'"
```

### Import Errors
```cmd
REM Ensure you're in the correct directory
cd critical_minerals

REM Run Python from the project directory
python main.py --manual
```

## Contributing

This is a production-ready implementation based on the Steve Zissou Geopolitical Macro Strategy. For modifications:

1. Update scoring logic in `scoring/` modules
2. Modify thresholds in `config.yaml`
3. Add new data sources in `data/scrapers.py`
4. Update tests in `tests/test_scoring.py`

## License

Proprietary - For authorized use only.

## Version History

- **v1.1** (2025-11-11): Production-ready implementation
  - Complete scoring engine (0-110 points)
  - Alert system (Discord + Email)
  - Portfolio constraints
  - Day 1 seeding protocol
  - Staleness detection
  - ASX exit logic

## Contact

For support or questions, contact the system administrator.

---

**Status**: ✅ PRODUCTION READY

**Last Updated**: 2025-11-11
