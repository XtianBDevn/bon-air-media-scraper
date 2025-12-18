"""Data models for scraper responses."""

from typing import Optional, List, Dict, Any
from datetime import datetime
from pydantic import BaseModel, Field, HttpUrl


class ScrapedPage(BaseModel):
    """Represents a scraped web page."""

    url: str
    status_code: int
    html: str
    title: Optional[str] = None
    text: Optional[str] = None
    links: List[str] = Field(default_factory=list)
    images: List[str] = Field(default_factory=list)
    headers: Dict[str, str] = Field(default_factory=dict)
    cookies: Dict[str, str] = Field(default_factory=dict)
    scraped_at: datetime = Field(default_factory=datetime.utcnow)
    scraper_mode: str = "basic"
    metadata: Dict[str, Any] = Field(default_factory=dict)

    class Config:
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }


class ScraperResult(BaseModel):
    """Result wrapper for scraping operations."""

    success: bool
    page: Optional[ScrapedPage] = None
    error: Optional[str] = None
    attempts: int = 1
    duration_seconds: float = 0.0

    def raise_if_error(self) -> None:
        """Raise an exception if the scraping failed."""
        if not self.success and self.error:
            from .exceptions import ScraperError
            raise ScraperError(self.error)
