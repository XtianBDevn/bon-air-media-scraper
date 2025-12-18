"""
BAM Scraper - Modular, adaptive web scraper for Bon Air Media projects.

A lightweight yet powerful web scraping library with:
- Adaptive scraping (basic HTTP + JavaScript rendering fallback)
- Anti-detection features (rotating user agents, rate limiting, proxy support)
- Clean, modular architecture for easy integration
- Async support for high-performance scraping
"""

from .scraper import Scraper
from .config import ScraperConfig, ScraperMode
from .models import ScrapedPage, ScraperResult
from .exceptions import ScraperError, RateLimitError, ProxyError

__version__ = "0.1.0"
__all__ = [
    "Scraper",
    "ScraperConfig",
    "ScraperMode",
    "ScrapedPage",
    "ScraperResult",
    "ScraperError",
    "RateLimitError",
    "ProxyError",
]
