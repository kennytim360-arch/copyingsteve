"""Database connection and utility functions for Critical Minerals Signal Generator."""

import sqlite3
import json
from datetime import datetime, timedelta
from pathlib import Path
from typing import Dict, List, Optional, Any
import os

# Database path
DB_PATH = os.getenv('CRITICAL_MINERALS_DB_PATH', 'critical_minerals.db')


class Database:
    """Database connection and operations manager."""

    def __init__(self, db_path: str = DB_PATH):
        """Initialize database connection."""
        self.db_path = db_path
        self.conn = None

    def connect(self):
        """Establish database connection."""
        self.conn = sqlite3.connect(self.db_path)
        self.conn.row_factory = sqlite3.Row  # Return rows as dictionaries
        return self.conn

    def close(self):
        """Close database connection."""
        if self.conn:
            self.conn.close()

    def __enter__(self):
        """Context manager entry."""
        self.connect()
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit."""
        if self.conn:
            if exc_type is None:
                self.conn.commit()
            else:
                self.conn.rollback()
            self.close()

    def initialize_schema(self):
        """Initialize database schema from SQL file."""
        schema_path = Path(__file__).parent / 'schema.sql'
        with open(schema_path, 'r') as f:
            schema_sql = f.read()

        with self.connect() as conn:
            conn.executescript(schema_sql)
            conn.commit()

    def save_score_history(self, ticker: str, date: str, score: int, signal: str,
                          policy_score: int, institutional_score: int,
                          velocity_score: int, bonus_score: int,
                          confidence_policy: float = 1.0,
                          confidence_institutional: float = 0.9,
                          confidence_velocity: float = 0.6,
                          source_quotes: List[str] = None,
                          reason: str = None):
        """Save score to history table."""
        cursor = self.conn.cursor()
        cursor.execute("""
            INSERT OR REPLACE INTO score_history
            (ticker, date, score, signal, policy_score, institutional_score,
             velocity_score, bonus_score, confidence_policy, confidence_institutional,
             confidence_velocity, source_quotes, reason)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (ticker, date, score, signal, policy_score, institutional_score,
              velocity_score, bonus_score, confidence_policy, confidence_institutional,
              confidence_velocity, json.dumps(source_quotes or []), reason))
        self.conn.commit()

    def save_current_signal(self, ticker: str, signal_data: Dict[str, Any]):
        """Save current signal to current_signals table."""
        cursor = self.conn.cursor()
        cursor.execute("""
            INSERT OR REPLACE INTO current_signals
            (ticker, generated_at, score, signal, staleness_days,
             policy_score, institutional_score, velocity_score, bonus_score,
             risk_flags, reason, source_quotes, execution_guidance)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            ticker,
            signal_data['generated_at'],
            signal_data['score'],
            signal_data['signal'],
            signal_data.get('staleness_days', 0),
            signal_data['policy_score'],
            signal_data['institutional_score'],
            signal_data['velocity_score'],
            signal_data['bonus_score'],
            json.dumps(signal_data.get('risk_flags', [])),
            signal_data.get('reason'),
            json.dumps(signal_data.get('source_quotes', [])),
            signal_data.get('execution_guidance')
        ))
        self.conn.commit()

    def get_score_history(self, ticker: str, days: int = 7) -> List[Dict[str, Any]]:
        """Get score history for a ticker over the last N days."""
        cursor = self.conn.cursor()
        cutoff_date = (datetime.now() - timedelta(days=days)).strftime('%Y-%m-%d')
        cursor.execute("""
            SELECT * FROM score_history
            WHERE ticker = ? AND date >= ?
            ORDER BY date DESC
        """, (ticker, cutoff_date))

        rows = cursor.fetchall()
        return [dict(row) for row in rows]

    def get_current_signal(self, ticker: str) -> Optional[Dict[str, Any]]:
        """Get current signal for a ticker."""
        cursor = self.conn.cursor()
        cursor.execute("""
            SELECT * FROM current_signals WHERE ticker = ?
        """, (ticker,))

        row = cursor.fetchone()
        if row:
            signal_dict = dict(row)
            # Parse JSON fields
            signal_dict['risk_flags'] = json.loads(signal_dict.get('risk_flags', '[]'))
            signal_dict['source_quotes'] = json.loads(signal_dict.get('source_quotes', '[]'))
            return signal_dict
        return None

    def get_all_current_signals(self) -> List[Dict[str, Any]]:
        """Get all current signals."""
        cursor = self.conn.cursor()
        cursor.execute("SELECT * FROM current_signals ORDER BY score DESC")

        rows = cursor.fetchall()
        signals = []
        for row in rows:
            signal_dict = dict(row)
            signal_dict['risk_flags'] = json.loads(signal_dict.get('risk_flags', '[]'))
            signal_dict['source_quotes'] = json.loads(signal_dict.get('source_quotes', '[]'))
            signals.append(signal_dict)
        return signals

    def add_to_review_queue(self, ticker: str, signal_data: Dict[str, Any]):
        """Add signal to manual review queue."""
        cursor = self.conn.cursor()
        cursor.execute("""
            INSERT INTO manual_review_queue
            (ticker, added_at, signal_data, status)
            VALUES (?, ?, ?, 'pending')
        """, (ticker, datetime.now().isoformat(), json.dumps(signal_data)))
        self.conn.commit()

    def save_policy_event(self, ticker: str, event_type: str, event_date: str,
                         event_value: Optional[float] = None,
                         source_url: str = None, source_quote: str = None,
                         expires_at: str = None):
        """Save policy event."""
        cursor = self.conn.cursor()
        cursor.execute("""
            INSERT INTO policy_events
            (ticker, event_type, event_date, event_value, source_url, source_quote, expires_at)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (ticker, event_type, event_date, event_value, source_url, source_quote, expires_at))
        self.conn.commit()

    def get_policy_events(self, ticker: str) -> List[Dict[str, Any]]:
        """Get all policy events for a ticker."""
        cursor = self.conn.cursor()
        cursor.execute("""
            SELECT * FROM policy_events
            WHERE ticker = ?
            ORDER BY event_date DESC
        """, (ticker,))

        rows = cursor.fetchall()
        return [dict(row) for row in rows]

    def save_institutional_holding(self, ticker: str, filing_date: str,
                                  institution: str = None, stake_percent: float = None,
                                  dollar_value: float = None, shares: int = None,
                                  change_type: str = None, source_type: str = None,
                                  source_url: str = None):
        """Save institutional holding data."""
        cursor = self.conn.cursor()
        cursor.execute("""
            INSERT INTO institutional_holdings
            (ticker, filing_date, institution, stake_percent, dollar_value,
             shares, change_type, source_type, source_url)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (ticker, filing_date, institution, stake_percent, dollar_value,
              shares, change_type, source_type, source_url))
        self.conn.commit()

    def get_institutional_holdings(self, ticker: str) -> List[Dict[str, Any]]:
        """Get institutional holdings for a ticker."""
        cursor = self.conn.cursor()
        cursor.execute("""
            SELECT * FROM institutional_holdings
            WHERE ticker = ?
            ORDER BY filing_date DESC
            LIMIT 10
        """, (ticker,))

        rows = cursor.fetchall()
        return [dict(row) for row in rows]

    def save_velocity_event(self, ticker: str, event_type: str, event_date: str,
                           event_value: str = None, source_url: str = None,
                           confidence: float = 0.6):
        """Save velocity event."""
        cursor = self.conn.cursor()
        cursor.execute("""
            INSERT INTO velocity_events
            (ticker, event_type, event_date, event_value, source_url, confidence)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (ticker, event_type, event_date, event_value, source_url, confidence))
        self.conn.commit()

    def get_velocity_events(self, ticker: str) -> List[Dict[str, Any]]:
        """Get velocity events for a ticker."""
        cursor = self.conn.cursor()
        cursor.execute("""
            SELECT * FROM velocity_events
            WHERE ticker = ?
            ORDER BY event_date DESC
        """, (ticker,))

        rows = cursor.fetchall()
        return [dict(row) for row in rows]


# Convenience functions for quick access
def get_db() -> Database:
    """Get a database instance."""
    return Database()


def init_database():
    """Initialize the database with schema."""
    db = Database()
    db.connect()
    db.initialize_schema()
    db.close()
    print(f"Database initialized at {DB_PATH}")


if __name__ == '__main__':
    # Initialize database when run directly
    init_database()
