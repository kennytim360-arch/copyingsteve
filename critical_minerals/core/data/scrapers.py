"""Data scrapers for policy, institutional, and velocity signals."""

import requests
import feedparser
from bs4 import BeautifulSoup
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any
import re
import logging
import time
import yaml
from pathlib import Path

logger = logging.getLogger(__name__)


def load_config() -> Dict:
    """Load configuration from config.yaml."""
    config_path = Path(__file__).parent.parent.parent / 'config' / 'config.yaml'
    with open(config_path, 'r') as f:
        return yaml.safe_load(f)


class PolicyScraper:
    """Scraper for Tier 1 policy signals (confidence: 1.0)."""

    def __init__(self):
        self.config = load_config()
        self.sources = self.config['data_sources']['tier1_policy']['sources']
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'CriticalMineralsBot/1.0 (Research purposes)'
        })

    def scrape_whitehouse_rss(self) -> List[Dict[str, Any]]:
        """Scrape White House Presidential Actions RSS feed."""
        try:
            feed = feedparser.parse(self.sources['whitehouse_rss'])
            events = []

            for entry in feed.entries[:20]:  # Last 20 entries
                title = entry.get('title', '').lower()
                description = entry.get('summary', '').lower()
                pub_date = entry.get('published_parsed')

                # Look for critical minerals, rare earths, Section 232, etc.
                keywords = [
                    'critical mineral', 'rare earth', 'section 232',
                    'lithium', 'cobalt', 'graphite', 'tungsten',
                    'supply chain', 'mining'
                ]

                if any(keyword in title or keyword in description for keyword in keywords):
                    events.append({
                        'source': 'whitehouse',
                        'title': entry.get('title'),
                        'description': entry.get('summary'),
                        'date': datetime(*pub_date[:6]).strftime('%Y-%m-%d') if pub_date else None,
                        'url': entry.get('link'),
                        'type': 'policy_announcement'
                    })

            logger.info(f"Scraped {len(events)} policy events from White House RSS")
            return events

        except Exception as e:
            logger.error(f"Error scraping White House RSS: {e}")
            return []

    def scrape_ustr_press(self) -> List[Dict[str, Any]]:
        """Scrape USTR press releases (tariffs, trade actions)."""
        try:
            response = self.session.get(self.sources['ustr_press'], timeout=30)
            response.raise_for_status()
            soup = BeautifulSoup(response.content, 'html.parser')

            events = []
            # Note: This is a simplified scraper - actual implementation would need
            # to be tailored to the current USTR website structure
            # For now, we'll return empty and rely on manual data entry
            logger.info("USTR scraper: Manual review required")
            return events

        except Exception as e:
            logger.error(f"Error scraping USTR: {e}")
            return []

    def scrape_defense_contracts(self) -> List[Dict[str, Any]]:
        """Scrape DoD contracts for critical mineral companies."""
        try:
            response = self.session.get(self.sources['defense_contracts'], timeout=30)
            response.raise_for_status()

            events = []
            # Note: This would need to parse the actual DoD contracts page
            # Looking for ticker mentions and dollar amounts
            logger.info("Defense contracts scraper: Manual review required")
            return events

        except Exception as e:
            logger.error(f"Error scraping Defense contracts: {e}")
            return []

    def scrape_exim_news(self) -> List[Dict[str, Any]]:
        """Scrape Export-Import Bank news for LOI announcements."""
        try:
            response = self.session.get(self.sources['exim_news'], timeout=30)
            response.raise_for_status()

            events = []
            # Parse EXIM Bank LOI announcements
            logger.info("EXIM scraper: Manual review required")
            return events

        except Exception as e:
            logger.error(f"Error scraping EXIM news: {e}")
            return []

    def scrape_usgs_mineral(self) -> List[Dict[str, Any]]:
        """Scrape USGS mineral commodity summaries."""
        try:
            response = self.session.get(self.sources['usgs_mineral'], timeout=30)
            response.raise_for_status()

            events = []
            # Parse USGS critical minerals lists and risk assessments
            logger.info("USGS scraper: Manual review required")
            return events

        except Exception as e:
            logger.error(f"Error scraping USGS: {e}")
            return []

    def scrape_all(self) -> List[Dict[str, Any]]:
        """Scrape all policy sources."""
        all_events = []

        all_events.extend(self.scrape_whitehouse_rss())
        all_events.extend(self.scrape_ustr_press())
        all_events.extend(self.scrape_defense_contracts())
        all_events.extend(self.scrape_exim_news())
        all_events.extend(self.scrape_usgs_mineral())

        return all_events


class InstitutionalScraper:
    """Scraper for Tier 2 institutional signals (confidence: 0.9)."""

    def __init__(self):
        self.config = load_config()
        self.sources = self.config['data_sources']['tier2_institutional']['sources']
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'CriticalMineralsBot/1.0 (Research purposes)'
        })

    def scrape_sec_13f(self, ticker: str) -> List[Dict[str, Any]]:
        """
        Scrape SEC 13F filings for institutional holdings.

        Note: This is a simplified implementation. In production, you would:
        1. Use SEC EDGAR API
        2. Parse XML filings
        3. Track quarter-over-quarter changes
        """
        try:
            # SEC EDGAR search URL
            base_url = "https://www.sec.gov/cgi-bin/browse-edgar"
            params = {
                'action': 'getcompany',
                'CIK': ticker,
                'type': '13F',
                'dateb': '',
                'owner': 'exclude',
                'count': 10
            }

            response = self.session.get(base_url, params=params, timeout=30)
            response.raise_for_status()

            holdings = []
            logger.info(f"SEC 13F scraper for {ticker}: Manual review required")
            return holdings

        except Exception as e:
            logger.error(f"Error scraping SEC 13F for {ticker}: {e}")
            return []

    def scrape_sec_form4(self, ticker: str) -> List[Dict[str, Any]]:
        """Scrape SEC Form 4 filings for insider transactions."""
        try:
            base_url = "https://www.sec.gov/cgi-bin/browse-edgar"
            params = {
                'action': 'getcompany',
                'CIK': ticker,
                'type': '4',
                'dateb': '',
                'owner': 'include',
                'count': 20
            }

            response = self.session.get(base_url, params=params, timeout=30)
            response.raise_for_status()

            transactions = []
            logger.info(f"SEC Form 4 scraper for {ticker}: Manual review required")
            return transactions

        except Exception as e:
            logger.error(f"Error scraping SEC Form 4 for {ticker}: {e}")
            return []

    def scrape_openinsider(self, ticker: str) -> List[Dict[str, Any]]:
        """Scrape OpenInsider for insider trading data."""
        try:
            url = f"http://openinsider.com/screener?s={ticker}"
            response = self.session.get(url, timeout=30)
            response.raise_for_status()

            soup = BeautifulSoup(response.content, 'html.parser')
            transactions = []

            # Parse insider transaction table
            table = soup.find('table', {'class': 'tinytable'})
            if table:
                rows = table.find_all('tr')[1:]  # Skip header
                for row in rows[:10]:  # Last 10 transactions
                    cols = row.find_all('td')
                    if len(cols) >= 9:
                        transactions.append({
                            'ticker': ticker,
                            'date': cols[1].text.strip(),
                            'insider': cols[3].text.strip(),
                            'transaction_type': cols[5].text.strip(),
                            'shares': cols[7].text.strip(),
                            'value': cols[8].text.strip(),
                            'source': 'openinsider'
                        })

            logger.info(f"Scraped {len(transactions)} insider transactions for {ticker}")
            return transactions

        except Exception as e:
            logger.error(f"Error scraping OpenInsider for {ticker}: {e}")
            return []

    def scrape_all(self, ticker: str) -> Dict[str, List[Dict[str, Any]]]:
        """Scrape all institutional sources for a ticker."""
        return {
            '13f': self.scrape_sec_13f(ticker),
            'form4': self.scrape_sec_form4(ticker),
            'openinsider': self.scrape_openinsider(ticker)
        }


class VelocityScraper:
    """Scraper for Tier 3 velocity signals (confidence: 0.6)."""

    def __init__(self):
        self.config = load_config()
        self.sources = self.config['data_sources']['tier3_velocity']['sources']
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'CriticalMineralsBot/1.0 (Research purposes)'
        })

    def scrape_fast41_dashboard(self) -> List[Dict[str, Any]]:
        """
        Scrape FAST-41 dashboard for permit tracking.

        Note: This requires careful parsing of the FAST-41 dashboard,
        which is a complex web application. Manual review recommended.
        """
        try:
            response = self.session.get(self.sources['fast41_dashboard'], timeout=30)
            response.raise_for_status()

            projects = []
            logger.info("FAST-41 scraper: Manual review required (complex dashboard)")
            return projects

        except Exception as e:
            logger.error(f"Error scraping FAST-41: {e}")
            return []

    def scrape_asx_announcements(self, ticker: str) -> List[Dict[str, Any]]:
        """Scrape ASX announcements for Australian companies."""
        try:
            # ASX announcement URL pattern
            url = f"https://www.asx.com.au/asx/statistics/announcements.do?by=asxCode&asxCode={ticker}"
            response = self.session.get(url, timeout=30)
            response.raise_for_status()

            announcements = []
            logger.info(f"ASX scraper for {ticker}: Manual review required")
            return announcements

        except Exception as e:
            logger.error(f"Error scraping ASX for {ticker}: {e}")
            return []

    def scrape_all(self) -> Dict[str, List[Dict[str, Any]]]:
        """Scrape all velocity sources."""
        return {
            'fast41': self.scrape_fast41_dashboard(),
            'asx': []  # ASX is ticker-specific
        }


def scrape_all_sources() -> Dict[str, Any]:
    """
    Main function to scrape all data sources.

    Returns:
        Dictionary with scraped data from all tiers
    """
    logger.info("Starting data collection from all sources")

    policy_scraper = PolicyScraper()
    institutional_scraper = InstitutionalScraper()
    velocity_scraper = VelocityScraper()

    # Scrape policy sources (Tier 1)
    logger.info("Scraping Tier 1: Policy sources")
    policy_data = policy_scraper.scrape_all()

    # Scrape institutional sources (Tier 2) for all tickers
    logger.info("Scraping Tier 2: Institutional sources")
    config = load_config()
    all_tickers = []
    for tier in config['ticker_universe'].values():
        all_tickers.extend(tier)

    institutional_data = {}
    for ticker in all_tickers:
        logger.info(f"Scraping institutional data for {ticker}")
        institutional_data[ticker] = institutional_scraper.scrape_all(ticker)
        time.sleep(1)  # Rate limiting

    # Scrape velocity sources (Tier 3)
    logger.info("Scraping Tier 3: Velocity sources")
    velocity_data = velocity_scraper.scrape_all()

    logger.info("Data collection complete")

    return {
        'policy': policy_data,
        'institutional': institutional_data,
        'velocity': velocity_data,
        'timestamp': datetime.now().isoformat()
    }


if __name__ == '__main__':
    # Test scraping
    logging.basicConfig(level=logging.INFO)
    data = scrape_all_sources()
    print(f"Collected data: {len(data['policy'])} policy events")
