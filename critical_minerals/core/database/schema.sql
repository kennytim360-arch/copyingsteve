-- Critical Minerals Signal Generator Database Schema
-- Version 1.1

-- Score history table (tracks all historical scores and signals)
CREATE TABLE IF NOT EXISTS score_history (
    schema_version TEXT NOT NULL DEFAULT 'v1.1',
    ticker TEXT NOT NULL,
    date TEXT NOT NULL,
    score INTEGER NOT NULL,
    signal TEXT NOT NULL,
    policy_score INTEGER NOT NULL,
    institutional_score INTEGER NOT NULL,
    velocity_score INTEGER NOT NULL,
    bonus_score INTEGER NOT NULL,
    confidence_policy REAL NOT NULL DEFAULT 1.0,
    confidence_institutional REAL NOT NULL DEFAULT 0.9,
    confidence_velocity REAL NOT NULL DEFAULT 0.6,
    source_quotes TEXT,  -- JSON array of quote strings
    reason TEXT,
    PRIMARY KEY (ticker, date)
);

-- Current signals table (most recent signal per ticker)
CREATE TABLE IF NOT EXISTS current_signals (
    ticker TEXT PRIMARY KEY,
    generated_at TEXT NOT NULL,
    score INTEGER NOT NULL,
    signal TEXT NOT NULL,
    staleness_days INTEGER NOT NULL DEFAULT 0,
    policy_score INTEGER NOT NULL,
    institutional_score INTEGER NOT NULL,
    velocity_score INTEGER NOT NULL,
    bonus_score INTEGER NOT NULL,
    risk_flags TEXT,  -- JSON array of risk flag strings
    reason TEXT,
    source_quotes TEXT,  -- JSON array of quote strings
    execution_guidance TEXT
);

-- Portfolio constraints configuration
CREATE TABLE IF NOT EXISTS portfolio_constraints (
    config_key TEXT PRIMARY KEY,
    config_value TEXT NOT NULL
);

-- Insert default portfolio constraints
INSERT OR IGNORE INTO portfolio_constraints (config_key, config_value) VALUES
    ('max_positions', '5'),
    ('sector_limits', '{"us_refiner": 1, "asx_feedstock": 1, "lithium": 1, "graphite": 1, "deepsea": 1, "uranium": 1}');

-- Manual review queue (for low-confidence signals)
CREATE TABLE IF NOT EXISTS manual_review_queue (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    ticker TEXT NOT NULL,
    added_at TEXT NOT NULL,
    reviewed_at TEXT,
    signal_data TEXT NOT NULL,  -- JSON snapshot of signal
    reviewer_notes TEXT,
    status TEXT NOT NULL DEFAULT 'pending'  -- pending, approved, rejected
);

-- Data source cache (track last successful fetch times)
CREATE TABLE IF NOT EXISTS data_source_cache (
    source_name TEXT PRIMARY KEY,
    last_fetch TEXT NOT NULL,
    last_success TEXT,
    fetch_count INTEGER NOT NULL DEFAULT 0,
    error_count INTEGER NOT NULL DEFAULT 0,
    last_error TEXT
);

-- Policy events (Section 232, DASH grants, FAST-41 permits)
CREATE TABLE IF NOT EXISTS policy_events (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    ticker TEXT NOT NULL,
    event_type TEXT NOT NULL,  -- section_232_investigation, section_232_tariff, dash_grant, fast41_permit, fast41_draft_eis
    event_date TEXT NOT NULL,
    event_value REAL,  -- dollar amount for grants, null for binary events
    source_url TEXT,
    source_quote TEXT,
    expires_at TEXT  -- for time-limited events like investigations
);

-- Institutional holdings (13F, Form 4, etc.)
CREATE TABLE IF NOT EXISTS institutional_holdings (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    ticker TEXT NOT NULL,
    filing_date TEXT NOT NULL,
    institution TEXT,
    stake_percent REAL,
    dollar_value REAL,
    shares INTEGER,
    change_type TEXT,  -- new_position, increased, decreased, closed
    source_type TEXT,  -- 13f, form4, openinsider
    source_url TEXT
);

-- Insider transactions
CREATE TABLE IF NOT EXISTS insider_transactions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    ticker TEXT NOT NULL,
    transaction_date TEXT NOT NULL,
    insider_name TEXT,
    transaction_type TEXT,  -- buy, sell
    dollar_value REAL,
    shares INTEGER,
    source_url TEXT
);

-- Velocity events (FAST-41 pipeline, divestments, operational dates)
CREATE TABLE IF NOT EXISTS velocity_events (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    ticker TEXT NOT NULL,
    event_type TEXT NOT NULL,  -- fast41_active, chinese_divestment, operational_date, asx_feedstock
    event_date TEXT NOT NULL,
    event_value TEXT,  -- date string for operational_date, boolean for others
    source_url TEXT,
    confidence REAL NOT NULL DEFAULT 0.6
);

-- Create indexes for performance
CREATE INDEX IF NOT EXISTS idx_score_history_ticker ON score_history(ticker);
CREATE INDEX IF NOT EXISTS idx_score_history_date ON score_history(date);
CREATE INDEX IF NOT EXISTS idx_policy_events_ticker ON policy_events(ticker);
CREATE INDEX IF NOT EXISTS idx_institutional_holdings_ticker ON institutional_holdings(ticker);
CREATE INDEX IF NOT EXISTS idx_insider_transactions_ticker ON insider_transactions(ticker);
CREATE INDEX IF NOT EXISTS idx_velocity_events_ticker ON velocity_events(ticker);
