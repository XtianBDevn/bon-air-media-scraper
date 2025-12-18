"""Custom exceptions for the scraper."""


class ScraperError(Exception):
    """Base exception for scraper errors."""
    pass


class RateLimitError(ScraperError):
    """Raised when rate limiting is triggered."""
    pass


class ProxyError(ScraperError):
    """Raised when proxy-related issues occur."""
    pass


class JavaScriptRenderError(ScraperError):
    """Raised when JavaScript rendering fails."""
    pass


class ValidationError(ScraperError):
    """Raised when response validation fails."""
    pass
