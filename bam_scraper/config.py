"""Configuration models for the scraper."""

from enum import Enum
from typing import Optional, List
from pydantic import BaseModel, Field


class ScraperMode(str, Enum):
    """Scraping mode selection."""
    BASIC = "basic"  # requests + BeautifulSoup
    JAVASCRIPT = "javascript"  # Playwright/Selenium for JS rendering
    ADAPTIVE = "adaptive"  # Try basic first, fallback to JS if needed


class ScraperConfig(BaseModel):
    """Configuration for the web scraper."""

    # Core settings
    mode: ScraperMode = ScraperMode.ADAPTIVE
    timeout: int = Field(default=30, description="Request timeout in seconds")
    retry_attempts: int = Field(default=3, description="Number of retry attempts")
    retry_delay: float = Field(default=1.0, description="Delay between retries in seconds")

    # Anti-detection settings
    use_random_user_agent: bool = Field(default=True, description="Rotate user agents")
    rate_limit_delay: float = Field(default=1.0, description="Delay between requests in seconds")
    rate_limit_jitter: float = Field(default=0.5, description="Random jitter to add to delays")

    # Proxy settings
    proxies: Optional[List[str]] = Field(default=None, description="List of proxy URLs")
    rotate_proxies: bool = Field(default=False, description="Rotate through proxies")

    # JavaScript rendering settings (Playwright)
    headless: bool = Field(default=True, description="Run browser in headless mode")
    wait_for_selector: Optional[str] = Field(default=None, description="CSS selector to wait for")
    wait_for_timeout: int = Field(default=5000, description="Wait timeout in milliseconds")

    # Response validation
    verify_ssl: bool = Field(default=True, description="Verify SSL certificates")
    follow_redirects: bool = Field(default=True, description="Follow HTTP redirects")
    max_redirects: int = Field(default=10, description="Maximum number of redirects")

    # Content settings
    parse_html: bool = Field(default=True, description="Parse HTML with BeautifulSoup")
    extract_links: bool = Field(default=False, description="Extract all links from page")
    extract_images: bool = Field(default=False, description="Extract all image URLs")

    class Config:
        use_enum_values = True
