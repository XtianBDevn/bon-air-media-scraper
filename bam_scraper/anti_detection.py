"""Anti-detection utilities for web scraping."""

import random
import time
from typing import Optional, List
from fake_useragent import UserAgent


class AntiDetection:
    """Handles anti-detection measures for web scraping."""

    def __init__(
        self,
        use_random_user_agent: bool = True,
        proxies: Optional[List[str]] = None,
        rotate_proxies: bool = False,
    ):
        self.use_random_user_agent = use_random_user_agent
        self.proxies = proxies or []
        self.rotate_proxies = rotate_proxies
        self.proxy_index = 0
        self._ua = UserAgent() if use_random_user_agent else None

    def get_user_agent(self) -> str:
        """Get a random user agent string."""
        if self.use_random_user_agent and self._ua:
            return self._ua.random
        return "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"

    def get_headers(self, custom_headers: Optional[dict] = None) -> dict:
        """Generate headers with anti-detection measures."""
        headers = {
            "User-Agent": self.get_user_agent(),
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
            "Accept-Language": "en-US,en;q=0.5",
            "Accept-Encoding": "gzip, deflate, br",
            "DNT": "1",
            "Connection": "keep-alive",
            "Upgrade-Insecure-Requests": "1",
        }

        if custom_headers:
            headers.update(custom_headers)

        return headers

    def get_proxy(self) -> Optional[str]:
        """Get the next proxy in rotation."""
        if not self.proxies:
            return None

        if self.rotate_proxies:
            proxy = self.proxies[self.proxy_index]
            self.proxy_index = (self.proxy_index + 1) % len(self.proxies)
            return proxy

        return random.choice(self.proxies)

    @staticmethod
    def delay_with_jitter(base_delay: float, jitter: float = 0.5) -> None:
        """Add a random delay to mimic human behavior."""
        delay = base_delay + random.uniform(0, jitter)
        time.sleep(delay)

    @staticmethod
    def random_delay(min_seconds: float = 1.0, max_seconds: float = 3.0) -> None:
        """Add a random delay between min and max seconds."""
        time.sleep(random.uniform(min_seconds, max_seconds))
