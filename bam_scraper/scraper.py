"""Main scraper class with adaptive mode support."""
import time

from typing import Optional

from .config import ScraperConfig, ScraperMode
from .models import ScrapedPage, ScraperResult
from .scrapers import BasicScraper, JavaScriptScraper
from .exceptions import ScraperError, JavaScriptRenderError


class Scraper:
    """
    Main scraper class with adaptive mode support.

    This class provides a unified interface for web scraping with:
    - Basic HTTP scraping (fast, lightweight)
    - JavaScript rendering (for dynamic content)
    - Adaptive mode (tries basic first, falls back to JS if needed)
    - Anti-detection features (rotating user agents, rate limiting, proxies)

    Example:
        >>> config = ScraperConfig(mode=ScraperMode.ADAPTIVE)
        >>> scraper = Scraper(config)
        >>> result = scraper.scrape("https://example.com")
        >>> print(result.page.title)
    """

    def __init__(self, config: Optional[ScraperConfig] = None):
        """
        Initialize the scraper.

        Args:
            config: Optional configuration. Uses defaults if not provided.
        """
        self.config = config or ScraperConfig()
        self._basic_scraper: Optional[BasicScraper] = None
        self._js_scraper: Optional[JavaScriptScraper] = None

    def _get_basic_scraper(self) -> BasicScraper:
        """Get or create basic scraper instance."""
        if self._basic_scraper is None:
            self._basic_scraper = BasicScraper(self.config)
        return self._basic_scraper

    def _get_js_scraper(self) -> JavaScriptScraper:
        """Get or create JavaScript scraper instance."""
        if self._js_scraper is None:
            self._js_scraper = JavaScriptScraper(self.config)
        return self._js_scraper

    def scrape(self, url: str) -> ScraperResult:
        """
        Scrape a URL using the configured mode.

        Args:
            url: The URL to scrape

        Returns:
            ScraperResult containing the scraped page or error information
        """
        start_time = time.time()
        attempts = 0

        try:
            if self.config.mode == ScraperMode.BASIC:
                attempts = 1
                page = self._scrape_basic(url)

            elif self.config.mode == ScraperMode.JAVASCRIPT:
                attempts = 1
                page = self._scrape_javascript(url)

            elif self.config.mode == ScraperMode.ADAPTIVE:
                page, attempts = self._scrape_adaptive(url)

            else:
                raise ScraperError(f"Unknown scraper mode: {self.config.mode}")

            duration = time.time() - start_time

            return ScraperResult(
                success=True,
                page=page,
                attempts=attempts,
                duration_seconds=duration,
            )

        except Exception as e:
            duration = time.time() - start_time

            return ScraperResult(
                success=False,
                error=str(e),
                attempts=attempts,
                duration_seconds=duration,
            )

    def _scrape_basic(self, url: str) -> ScrapedPage:
        """Scrape using basic HTTP requests."""
        scraper = self._get_basic_scraper()
        return scraper.scrape(url)

    def _scrape_javascript(self, url: str) -> ScrapedPage:
        """Scrape using JavaScript rendering."""
        scraper = self._get_js_scraper()
        return scraper.scrape(url)

    def _scrape_adaptive(self, url: str) -> tuple[ScrapedPage, int]:
        """
        Adaptive scraping: try basic first, fallback to JavaScript if needed.

        Returns:
            Tuple of (ScrapedPage, attempts_count)
        """
        # Try basic scraping first
        try:
            page = self._scrape_basic(url)

            # Check if page looks valid (has content)
            if self._is_valid_page(page):
                return page, 1

        except Exception:
            pass  # Fall through to JavaScript rendering

        # Fallback to JavaScript rendering
        page = self._scrape_javascript(url)
        return page, 2

    @staticmethod
    def _is_valid_page(page: ScrapedPage) -> bool:
        """
        Check if a scraped page appears valid.

        This is a simple heuristic - customize based on your needs.
        """
        # Check if we got HTML content
        if not page.html or len(page.html) < 100:
            return False

        # Check if page has a title
        if not page.title:
            return False

        # Check if status code is OK
        if page.status_code < 200 or page.status_code >= 400:
            return False

        return True

    def close(self) -> None:
        """Clean up resources."""
        if self._basic_scraper:
            self._basic_scraper.close()

        if self._js_scraper:
            self._js_scraper.close()

    def __enter__(self):
        """Context manager entry."""
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit."""
        self.close()
