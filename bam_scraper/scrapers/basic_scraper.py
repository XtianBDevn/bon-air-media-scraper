"""Basic HTTP scraper using requests and BeautifulSoup."""

import time
import requests
from typing import Optional
from tenacity import retry, stop_after_attempt, wait_exponential

from .base import BaseScraper
from ..models import ScrapedPage
from ..config import ScraperConfig
from ..anti_detection import AntiDetection
from ..parsers import HTMLParser
from ..exceptions import ScraperError


class BasicScraper(BaseScraper):
    """Lightweight scraper using requests + BeautifulSoup."""

    def __init__(self, config: ScraperConfig):
        super().__init__(config)
        self.anti_detection = AntiDetection(
            use_random_user_agent=config.use_random_user_agent,
            proxies=config.proxies,
            rotate_proxies=config.rotate_proxies,
        )
        self.session = requests.Session()
        self.last_request_time: Optional[float] = None

    def _apply_rate_limit(self) -> None:
        """Apply rate limiting between requests."""
        if self.last_request_time is not None:
            elapsed = time.time() - self.last_request_time
            delay = self.config.rate_limit_delay - elapsed

            if delay > 0:
                self.anti_detection.delay_with_jitter(
                    delay, self.config.rate_limit_jitter
                )

        self.last_request_time = time.time()

    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=1, max=10)
    )
    def _fetch_url(self, url: str) -> requests.Response:
        """Fetch URL with retries."""
        self._apply_rate_limit()

        headers = self.anti_detection.get_headers()
        proxy = self.anti_detection.get_proxy()

        proxies = {"http": proxy, "https": proxy} if proxy else None

        response = self.session.get(
            url,
            headers=headers,
            proxies=proxies,
            timeout=self.config.timeout,
            verify=self.config.verify_ssl,
            allow_redirects=self.config.follow_redirects,
        )
        response.raise_for_status()
        return response

    def scrape(self, url: str) -> ScrapedPage:
        """
        Scrape a URL using basic HTTP requests.

        Args:
            url: The URL to scrape

        Returns:
            ScrapedPage object with the scraped data
        """
        try:
            response = self._fetch_url(url)

            # Parse HTML if requested
            parser = HTMLParser(response.text, url) if self.config.parse_html else None

            page = ScrapedPage(
                url=url,
                status_code=response.status_code,
                html=response.text,
                title=parser.get_title() if parser else None,
                text=parser.get_text() if parser else None,
                links=parser.get_links() if parser and self.config.extract_links else [],
                images=parser.get_images() if parser and self.config.extract_images else [],
                headers=dict(response.headers),
                cookies=dict(response.cookies),
                scraper_mode="basic",
            )

            return page

        except requests.RequestException as e:
            raise ScraperError(f"Failed to scrape {url}: {str(e)}")

    def close(self) -> None:
        """Close the session."""
        self.session.close()
