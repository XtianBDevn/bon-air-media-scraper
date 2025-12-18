"""JavaScript-enabled scraper using Playwright."""

import time
from typing import Optional
from playwright.sync_api import sync_playwright, Browser, Page, TimeoutError as PlaywrightTimeout

from .base import BaseScraper
from ..models import ScrapedPage
from ..config import ScraperConfig
from ..anti_detection import AntiDetection
from ..parsers import HTMLParser
from ..exceptions import JavaScriptRenderError


class JavaScriptScraper(BaseScraper):
    """Scraper with JavaScript rendering support using Playwright."""

    def __init__(self, config: ScraperConfig):
        super().__init__(config)
        self.anti_detection = AntiDetection(
            use_random_user_agent=config.use_random_user_agent,
            proxies=config.proxies,
            rotate_proxies=config.rotate_proxies,
        )
        self.playwright = sync_playwright().start()
        self.browser: Optional[Browser] = None
        self.last_request_time: Optional[float] = None

    def _get_browser(self) -> Browser:
        """Get or create browser instance."""
        if self.browser is None:
            proxy_config = None
            proxy_url = self.anti_detection.get_proxy()

            if proxy_url:
                proxy_config = {"server": proxy_url}

            self.browser = self.playwright.chromium.launch(
                headless=self.config.headless,
                proxy=proxy_config,
            )

        return self.browser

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

    def scrape(self, url: str) -> ScrapedPage:
        """
        Scrape a URL with JavaScript rendering.

        Args:
            url: The URL to scrape

        Returns:
            ScrapedPage object with the scraped data
        """
        try:
            self._apply_rate_limit()

            browser = self._get_browser()
            context = browser.new_context(
                user_agent=self.anti_detection.get_user_agent()
            )
            page: Page = context.new_page()

            # Navigate to URL
            response = page.goto(url, timeout=self.config.timeout * 1000)

            # Wait for selector if specified
            if self.config.wait_for_selector:
                try:
                    page.wait_for_selector(
                        self.config.wait_for_selector,
                        timeout=self.config.wait_for_timeout
                    )
                except PlaywrightTimeout:
                    pass  # Continue anyway

            # Get page content
            html = page.content()
            status_code = response.status if response else 200

            # Parse HTML
            parser = HTMLParser(html, url) if self.config.parse_html else None

            scraped_page = ScrapedPage(
                url=url,
                status_code=status_code,
                html=html,
                title=parser.get_title() if parser else page.title(),
                text=parser.get_text() if parser else None,
                links=parser.get_links() if parser and self.config.extract_links else [],
                images=parser.get_images() if parser and self.config.extract_images else [],
                headers=dict(response.headers) if response else {},
                cookies={cookie["name"]: cookie["value"] for cookie in context.cookies()},
                scraper_mode="javascript",
            )

            # Cleanup
            page.close()
            context.close()

            return scraped_page

        except Exception as e:
            raise JavaScriptRenderError(f"Failed to scrape {url} with JavaScript: {str(e)}")

    def close(self) -> None:
        """Close the browser and playwright."""
        if self.browser:
            self.browser.close()
        self.playwright.stop()
