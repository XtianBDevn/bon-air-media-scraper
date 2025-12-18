"""Base scraper interface."""

from abc import ABC, abstractmethod
from typing import Optional
from ..models import ScrapedPage
from ..config import ScraperConfig


class BaseScraper(ABC):
    """Abstract base class for all scrapers."""

    def __init__(self, config: ScraperConfig):
        self.config = config

    @abstractmethod
    def scrape(self, url: str) -> ScrapedPage:
        """
        Scrape a URL and return the parsed page.

        Args:
            url: The URL to scrape

        Returns:
            ScrapedPage object containing the scraped data
        """
        pass

    @abstractmethod
    def close(self) -> None:
        """Clean up resources (browser instances, etc.)."""
        pass

    def __enter__(self):
        """Context manager entry."""
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit."""
        self.close()
