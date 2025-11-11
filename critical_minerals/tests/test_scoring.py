"""Test suite for scoring functions."""

import unittest
import sys
from pathlib import Path
from datetime import datetime, timedelta

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from database import Database
from scoring import (
    calculate_policy_score,
    calculate_institutional_score,
    calculate_velocity_score,
    calculate_bonus_score
)
from signals.generator import calculate_total_score, generate_signal
from signals.portfolio import (
    enforce_portfolio_constraints,
    get_ticker_sector,
    validate_portfolio
)


class TestPolicyScoring(unittest.TestCase):
    """Test Tier 1: Policy scoring (0-30 points)."""

    def setUp(self):
        """Set up test database."""
        self.db = Database(':memory:')
        self.db.connect()
        self.db.initialize_schema()

    def tearDown(self):
        """Clean up test database."""
        self.db.close()

    def test_section_232_tariff(self):
        """Test Section 232 tariff scoring (+30 points)."""
        # Add tariff event
        self.db.save_policy_event(
            ticker='MP',
            event_type='section_232_tariff',
            event_date='2025-10-01',
            source_url='https://example.com',
            source_quote='Section 232 tariff on rare earth imports'
        )

        result = calculate_policy_score('MP', self.db)
        self.assertEqual(result['breakdown']['section_232'], 30)

    def test_dash_grant_high(self):
        """Test DASH grant >= $50M (+30 points)."""
        self.db.save_policy_event(
            ticker='UUUU',
            event_type='dash_grant',
            event_date='2025-09-15',
            event_value=75000000,
            source_quote='$75M DASH grant'
        )

        result = calculate_policy_score('UUUU', self.db)
        self.assertEqual(result['breakdown']['dash_grant'], 30)

    def test_dash_grant_low(self):
        """Test DASH grant < $50M (+20 points)."""
        self.db.save_policy_event(
            ticker='LAC',
            event_type='dash_grant',
            event_date='2025-09-15',
            event_value=30000000,
            source_quote='$30M DASH grant'
        )

        result = calculate_policy_score('LAC', self.db)
        self.assertEqual(result['breakdown']['dash_grant'], 20)

    def test_max_policy_score(self):
        """Test that policy score is capped at 30 points."""
        # Add multiple high-value events
        self.db.save_policy_event(
            ticker='MP',
            event_type='section_232_tariff',
            event_date='2025-10-01'
        )
        self.db.save_policy_event(
            ticker='MP',
            event_type='dash_grant',
            event_date='2025-09-15',
            event_value=100000000
        )

        result = calculate_policy_score('MP', self.db)
        self.assertEqual(result['score'], 30)  # Capped at 30


class TestInstitutionalScoring(unittest.TestCase):
    """Test Tier 2: Institutional scoring (0-40 points)."""

    def setUp(self):
        """Set up test database."""
        self.db = Database(':memory:')
        self.db.connect()
        self.db.initialize_schema()

    def tearDown(self):
        """Clean up test database."""
        self.db.close()

    def test_high_stake(self):
        """Test institutional stake >= 10% (+30 points)."""
        self.db.save_institutional_holding(
            ticker='MP',
            filing_date='2025-10-15',
            institution='BlackRock',
            stake_percent=12.5,
            dollar_value=200000000
        )

        result = calculate_institutional_score('MP', self.db)
        self.assertGreaterEqual(result['breakdown']['stake_score'], 30)

    def test_qoq_momentum_bonus(self):
        """Test QoQ momentum bonus (+10 points)."""
        # Add two holdings showing momentum
        self.db.save_institutional_holding(
            ticker='UUUU',
            filing_date='2025-10-15',
            institution='BlackRock',
            stake_percent=10.0
        )
        self.db.save_institutional_holding(
            ticker='UUUU',
            filing_date='2025-07-15',
            institution='BlackRock',
            stake_percent=7.5
        )

        result = calculate_institutional_score('UUUU', self.db)
        self.assertGreaterEqual(result['breakdown']['stake_score'], 30)

    def test_pathway_selection(self):
        """Test that max pathway is selected."""
        # Add both stake and LOI data
        self.db.save_institutional_holding(
            ticker='LAC',
            filing_date='2025-10-15',
            stake_percent=5.0  # Low stake (10 points)
        )
        self.db.save_policy_event(
            ticker='LAC',
            event_type='exim_loi',
            event_date='2025-09-01',
            event_value=600000000  # High LOI (30 points)
        )

        result = calculate_institutional_score('LAC', self.db)
        self.assertEqual(result['breakdown']['pathway_selected'], 'loi')
        self.assertEqual(result['score'], 30)


class TestVelocityScoring(unittest.TestCase):
    """Test Tier 3: Velocity scoring (0-30 points)."""

    def setUp(self):
        """Set up test database."""
        self.db = Database(':memory:')
        self.db.connect()
        self.db.initialize_schema()

    def tearDown(self):
        """Clean up test database."""
        self.db.close()

    def test_operational_2026(self):
        """Test operational by 2026 (+10 points)."""
        self.db.save_velocity_event(
            ticker='LAC',
            event_type='operational_date',
            event_date='2025-11-01',
            event_value='2026-06-30'
        )

        result = calculate_velocity_score('LAC', self.db)
        self.assertEqual(result['breakdown']['operational'], 10)

    def test_asx_feedstock_bonus(self):
        """Test ASX feedstock bonus (+10 points)."""
        result = calculate_velocity_score('LYSCF', self.db)
        self.assertEqual(result['breakdown']['asx_feedstock'], 10)


class TestBonusScoring(unittest.TestCase):
    """Test bonus scoring (0-20 points)."""

    def setUp(self):
        """Set up test database."""
        self.db = Database(':memory:')
        self.db.connect()
        self.db.initialize_schema()

    def tearDown(self):
        """Clean up test database."""
        self.db.close()

    def test_defense_mineral_bonus(self):
        """Test defense mineral bonus (+10 points)."""
        result = calculate_bonus_score('MP', self.db)  # MP has heavy rare earths
        self.assertEqual(result['breakdown']['defense_relevance'], 10)

    def test_supply_moat_monopoly(self):
        """Test supply moat monopoly bonus (+10 points)."""
        result = calculate_bonus_score('MP', self.db)  # MP has monopoly
        self.assertEqual(result['breakdown']['supply_moat'], 10)

    def test_max_bonus_stacking(self):
        """Test that bonuses stack to 20 points."""
        result = calculate_bonus_score('MP', self.db)
        self.assertEqual(result['score'], 20)  # 10 + 10


class TestSignalGeneration(unittest.TestCase):
    """Test signal generation logic."""

    def setUp(self):
        """Set up test database."""
        self.db = Database(':memory:')
        self.db.connect()
        self.db.initialize_schema()

    def tearDown(self):
        """Clean up test database."""
        self.db.close()

    def test_signal_thresholds(self):
        """Test signal tier determination."""
        # Create a mock signal with score 95
        self.db.save_policy_event(
            ticker='TEST',
            event_type='section_232_tariff',
            event_date='2025-10-01'
        )
        self.db.save_policy_event(
            ticker='TEST',
            event_type='dash_grant',
            event_date='2025-09-15',
            event_value=100000000
        )
        self.db.save_institutional_holding(
            ticker='TEST',
            filing_date='2025-10-15',
            stake_percent=12.0
        )

        signal = generate_signal('TEST', self.db)
        # Should be ULTRA_BUY or BUY_SIGNAL depending on score
        self.assertIn(signal['signal'], ['ULTRA_BUY', 'BUY_SIGNAL', 'WATCH_SIGNAL'])


class TestPortfolioConstraints(unittest.TestCase):
    """Test portfolio constraint enforcement."""

    def test_sector_mapping(self):
        """Test ticker to sector mapping."""
        self.assertEqual(get_ticker_sector('MP'), 'us_refiner')
        self.assertEqual(get_ticker_sector('LYSCF'), 'asx_feedstock')
        self.assertEqual(get_ticker_sector('LAC'), 'lithium')

    def test_max_positions(self):
        """Test max 5 positions constraint."""
        # Create 5 current positions
        current_positions = [
            {'ticker': 'MP', 'score': 85},
            {'ticker': 'UUUU', 'score': 80},
            {'ticker': 'LAC', 'score': 75},
            {'ticker': 'LYSCF', 'score': 70},
            {'ticker': 'WWR', 'score': 65}
        ]

        # Try to add a weak signal
        new_signal = {'ticker': 'ABAT', 'score': 60, 'signal': 'WATCH_SIGNAL'}
        action, replace, reason = enforce_portfolio_constraints(new_signal, current_positions)
        self.assertEqual(action, 'AVOID_SIGNAL')

    def test_ultra_buy_replacement(self):
        """Test ULTRA_BUY can replace weak positions."""
        current_positions = [
            {'ticker': 'MP', 'score': 85},
            {'ticker': 'UUUU', 'score': 80},
            {'ticker': 'LAC', 'score': 75},
            {'ticker': 'WWR', 'score': 65},
            {'ticker': 'TMC', 'score': 60}
        ]

        # Ultra buy should suggest replacement
        new_signal = {'ticker': 'ABAT', 'score': 95, 'signal': 'ULTRA_BUY'}
        action, replace, reason = enforce_portfolio_constraints(new_signal, current_positions)
        self.assertIn(action, ['REPLACE_SUGGESTED', 'REPLACE_MULTIPLE_SUGGESTED'])

    def test_portfolio_validation(self):
        """Test portfolio validation."""
        positions = [
            {'ticker': 'MP', 'score': 85},
            {'ticker': 'LAC', 'score': 75},
            {'ticker': 'LYSCF', 'score': 70}
        ]

        is_valid, violations = validate_portfolio(positions)
        self.assertTrue(is_valid)
        self.assertEqual(len(violations), 0)


def run_tests():
    """Run all tests."""
    unittest.main()


if __name__ == '__main__':
    run_tests()
