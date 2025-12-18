# BAM Scraper - Bon Air Media Web Scraper

A modular, adaptive web scraping library designed for Bon Air Media projects. Built to be lightweight, flexible, and production-ready with anti-detection features.

## Features

- **Adaptive Scraping**: Automatically tries basic HTTP first, falls back to JavaScript rendering if needed
- **Anti-Detection**: Rotating user agents, rate limiting, proxy support
- **Modular Architecture**: Clean separation of concerns for easy customization
- **Production Ready**: Error handling, retries, timeouts, and comprehensive logging
- **Easy Integration**: Simple API, works with agents and various project types

## Installation

### From Source

```bash
cd /Users/christianbryant/Sites/bon-air-media/shared/python-webscraper
pip install -e .
```

### With Development Dependencies

```bash
pip install -e ".[dev]"
```

### Install Playwright Browsers (for JavaScript rendering)

```bash
playwright install chromium
```

## Quick Start

### Basic Usage

```python
from bam_scraper import Scraper, ScraperConfig

# Use default adaptive mode
scraper = Scraper()
result = scraper.scrape("https://example.com")

if result.success:
    page = result.page
    print(f"Title: {page.title}")
    print(f"Status: {page.status_code}")
    print(f"Mode used: {page.scraper_mode}")
else:
    print(f"Error: {result.error}")

scraper.close()
```

### Using Context Manager (Recommended)

```python
from bam_scraper import Scraper

with Scraper() as scraper:
    result = scraper.scrape("https://example.com")
    result.raise_if_error()  # Raises exception if scraping failed

    print(f"Title: {result.page.title}")
```

## Configuration

### Scraper Modes

```python
from bam_scraper import Scraper, ScraperConfig, ScraperMode

# Basic mode (fast, lightweight)
config = ScraperConfig(mode=ScraperMode.BASIC)
scraper = Scraper(config)

# JavaScript mode (handles dynamic content)
config = ScraperConfig(mode=ScraperMode.JAVASCRIPT)
scraper = Scraper(config)

# Adaptive mode (recommended - tries basic first)
config = ScraperConfig(mode=ScraperMode.ADAPTIVE)
scraper = Scraper(config)
```

### Anti-Detection Features

```python
from bam_scraper import Scraper, ScraperConfig

config = ScraperConfig(
    # Rotate user agents
    use_random_user_agent=True,

    # Rate limiting
    rate_limit_delay=2.0,  # 2 seconds between requests
    rate_limit_jitter=0.5,  # Add 0-0.5s random jitter

    # Proxy support
    proxies=["http://proxy1.com:8080", "http://proxy2.com:8080"],
    rotate_proxies=True,
)

with Scraper(config) as scraper:
    result = scraper.scrape("https://example.com")
```

### Extract Links and Images

```python
from bam_scraper import Scraper, ScraperConfig

config = ScraperConfig(
    extract_links=True,
    extract_images=True,
)

with Scraper(config) as scraper:
    result = scraper.scrape("https://example.com")

    print(f"Found {len(result.page.links)} links")
    print(f"Found {len(result.page.images)} images")

    for link in result.page.links[:5]:
        print(f"  - {link}")
```

### JavaScript Rendering with Selectors

```python
from bam_scraper import Scraper, ScraperConfig, ScraperMode

config = ScraperConfig(
    mode=ScraperMode.JAVASCRIPT,
    wait_for_selector=".content-loaded",  # Wait for this CSS selector
    wait_for_timeout=5000,  # 5 seconds max wait
    headless=True,  # Run browser in background
)

with Scraper(config) as scraper:
    result = scraper.scrape("https://spa-website.com")
```

## Advanced Usage

### Custom HTML Parsing

```python
from bam_scraper import Scraper
from bam_scraper.parsers import HTMLParser

with Scraper() as scraper:
    result = scraper.scrape("https://example.com")

    # Use the built-in parser for advanced queries
    parser = HTMLParser(result.page.html, result.page.url)

    # CSS selectors
    headings = parser.select("h1, h2, h3")

    # Find specific elements
    main_content = parser.find("div", class_="main-content")
```

### Error Handling

```python
from bam_scraper import Scraper, ScraperError, RateLimitError

with Scraper() as scraper:
    result = scraper.scrape("https://example.com")

    if not result.success:
        print(f"Scraping failed after {result.attempts} attempts")
        print(f"Error: {result.error}")
        print(f"Duration: {result.duration_seconds:.2f}s")
    else:
        print(f"Success! Got {len(result.page.html)} bytes")
```

### Batch Scraping with Rate Limiting

```python
from bam_scraper import Scraper, ScraperConfig

urls = [
    "https://example.com/page1",
    "https://example.com/page2",
    "https://example.com/page3",
]

config = ScraperConfig(
    rate_limit_delay=1.0,  # 1 second between requests
    retry_attempts=3,
)

with Scraper(config) as scraper:
    for url in urls:
        result = scraper.scrape(url)
        if result.success:
            print(f"✓ {url}: {result.page.title}")
        else:
            print(f"✗ {url}: {result.error}")
```

## Use Cases for Bon Air Media

### 1. Competitor Analysis

```python
from bam_scraper import Scraper, ScraperConfig

config = ScraperConfig(
    extract_links=True,
    rate_limit_delay=2.0,  # Be respectful
)

with Scraper(config) as scraper:
    result = scraper.scrape("https://competitor-site.com")

    # Analyze their service pages
    services = [link for link in result.page.links if '/services/' in link]
    print(f"Found {len(services)} service pages")
```

### 2. Content Aggregation for SaaS

```python
from bam_scraper import Scraper, ScraperConfig, ScraperMode

# For dynamic content sites
config = ScraperConfig(
    mode=ScraperMode.ADAPTIVE,
    extract_images=True,
)

with Scraper(config) as scraper:
    result = scraper.scrape("https://content-source.com")

    # Extract and process content for your SaaS
    content = {
        'title': result.page.title,
        'text': result.page.text,
        'images': result.page.images,
        'source_url': result.page.url,
    }
```

### 3. Price Monitoring

```python
from bam_scraper import Scraper
from bam_scraper.parsers import HTMLParser

with Scraper() as scraper:
    result = scraper.scrape("https://ecommerce-site.com/product")

    parser = HTMLParser(result.page.html, result.page.url)
    price_elem = parser.select_one(".price")

    if price_elem:
        price = price_elem.get_text().strip()
        print(f"Current price: {price}")
```

### 4. SEO Analysis

```python
from bam_scraper import Scraper, ScraperConfig

config = ScraperConfig(
    extract_links=True,
    extract_images=True,
)

with Scraper(config) as scraper:
    result = scraper.scrape("https://client-site.com")

    # SEO metrics
    print(f"Title: {result.page.title}")
    print(f"Internal links: {len(result.page.links)}")
    print(f"Images: {len(result.page.images)}")
    print(f"Page size: {len(result.page.html)} bytes")
```

## Integration with Agents

The scraper is designed to be easily used by AI agents:

```python
from bam_scraper import Scraper

def agent_scrape_task(url: str) -> dict:
    """Simple interface for agents to scrape URLs."""
    with Scraper() as scraper:
        result = scraper.scrape(url)

        return {
            'success': result.success,
            'title': result.page.title if result.success else None,
            'content': result.page.text if result.success else None,
            'links': result.page.links if result.success else [],
            'error': result.error,
        }
```

## Configuration Reference

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `mode` | ScraperMode | ADAPTIVE | Scraping mode (BASIC, JAVASCRIPT, ADAPTIVE) |
| `timeout` | int | 30 | Request timeout in seconds |
| `retry_attempts` | int | 3 | Number of retry attempts |
| `use_random_user_agent` | bool | True | Rotate user agents |
| `rate_limit_delay` | float | 1.0 | Delay between requests (seconds) |
| `rate_limit_jitter` | float | 0.5 | Random jitter to add (seconds) |
| `proxies` | List[str] | None | List of proxy URLs |
| `rotate_proxies` | bool | False | Rotate through proxies |
| `headless` | bool | True | Run browser in headless mode |
| `wait_for_selector` | str | None | CSS selector to wait for |
| `verify_ssl` | bool | True | Verify SSL certificates |
| `extract_links` | bool | False | Extract all links from page |
| `extract_images` | bool | False | Extract all image URLs |

## Development

### Run Tests

```bash
pytest tests/
```

### Code Formatting

```bash
black bam_scraper/
ruff check bam_scraper/
```

### Type Checking

```bash
mypy bam_scraper/
```

## Best Practices

1. **Use Context Managers**: Always use `with Scraper() as scraper:` to ensure cleanup
2. **Be Respectful**: Use rate limiting when scraping multiple pages
3. **Handle Errors**: Always check `result.success` before accessing `result.page`
4. **Start Simple**: Use ADAPTIVE mode - it tries basic first for speed
5. **Respect robots.txt**: Check site's scraping policy before large-scale scraping

## License

Copyright © 2025 Bon Air Media. All rights reserved.

---

**Made with ❤️ in Richmond, Virginia**

For support or questions, contact: info@bonairmedia.com
