"""HTML parsing utilities."""

from typing import List, Optional
from bs4 import BeautifulSoup
from urllib.parse import urljoin, urlparse


class HTMLParser:
    """Utilities for parsing HTML content."""

    def __init__(self, html: str, base_url: str):
        self.html = html
        self.base_url = base_url
        self.soup = BeautifulSoup(html, "lxml")

    def get_title(self) -> Optional[str]:
        """Extract page title."""
        title_tag = self.soup.find("title")
        return title_tag.get_text().strip() if title_tag else None

    def get_text(self) -> str:
        """Extract all text content from the page."""
        return self.soup.get_text(separator=" ", strip=True)

    def get_links(self, absolute: bool = True) -> List[str]:
        """Extract all links from the page."""
        links = []
        for link in self.soup.find_all("a", href=True):
            href = link["href"]
            if absolute:
                href = urljoin(self.base_url, href)
            links.append(href)
        return list(set(links))  # Remove duplicates

    def get_images(self, absolute: bool = True) -> List[str]:
        """Extract all image URLs from the page."""
        images = []
        for img in self.soup.find_all("img", src=True):
            src = img["src"]
            if absolute:
                src = urljoin(self.base_url, src)
            images.append(src)
        return list(set(images))  # Remove duplicates

    def select(self, selector: str) -> List:
        """Select elements using CSS selector."""
        return self.soup.select(selector)

    def select_one(self, selector: str):
        """Select first element matching CSS selector."""
        return self.soup.select_one(selector)

    def find_all(self, *args, **kwargs):
        """Find all elements matching criteria."""
        return self.soup.find_all(*args, **kwargs)

    def find(self, *args, **kwargs):
        """Find first element matching criteria."""
        return self.soup.find(*args, **kwargs)

    @staticmethod
    def is_valid_url(url: str) -> bool:
        """Check if a URL is valid."""
        try:
            result = urlparse(url)
            return all([result.scheme, result.netloc])
        except Exception:
            return False
