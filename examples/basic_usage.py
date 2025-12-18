"""Basic usage examples for BAM Scraper."""

from bam_scraper import Scraper, ScraperConfig, ScraperMode


def example_simple_scrape():
    """Simplest possible usage."""
    print("=== Simple Scrape ===")

    with Scraper() as scraper:
        result = scraper.scrape("https://example.com")

        if result.success:
            print(f"✓ Success!")
            print(f"  Title: {result.page.title}")
            print(f"  Status: {result.page.status_code}")
            print(f"  Mode: {result.page.scraper_mode}")
            print(f"  Duration: {result.duration_seconds:.2f}s")
        else:
            print(f"✗ Failed: {result.error}")


def example_extract_data():
    """Extract links and images from a page."""
    print("\n=== Extract Links & Images ===")

    config = ScraperConfig(
        extract_links=True,
        extract_images=True,
    )

    with Scraper(config) as scraper:
        result = scraper.scrape("https://example.com")

        if result.success:
            print(f"✓ Found {len(result.page.links)} links")
            print(f"✓ Found {len(result.page.images)} images")

            print("\nFirst 3 links:")
            for link in result.page.links[:3]:
                print(f"  - {link}")


def example_rate_limiting():
    """Scrape multiple pages with rate limiting."""
    print("\n=== Rate Limited Batch Scraping ===")

    urls = [
        "https://example.com",
        "https://example.org",
        "https://example.net",
    ]

    config = ScraperConfig(
        rate_limit_delay=1.0,  # 1 second between requests
        rate_limit_jitter=0.3,  # Add 0-0.3s random delay
    )

    with Scraper(config) as scraper:
        for url in urls:
            result = scraper.scrape(url)
            if result.success:
                print(f"✓ {url}: {result.page.title}")
            else:
                print(f"✗ {url}: {result.error}")


def example_javascript_mode():
    """Scrape a JavaScript-heavy site."""
    print("\n=== JavaScript Rendering ===")

    config = ScraperConfig(
        mode=ScraperMode.JAVASCRIPT,
        wait_for_selector="body",  # Wait for body to load
        headless=True,
    )

    with Scraper(config) as scraper:
        result = scraper.scrape("https://example.com")

        if result.success:
            print(f"✓ Rendered with JavaScript")
            print(f"  Title: {result.page.title}")
            print(f"  HTML length: {len(result.page.html)} bytes")


def example_error_handling():
    """Demonstrate error handling."""
    print("\n=== Error Handling ===")

    with Scraper() as scraper:
        # Try to scrape an invalid URL
        result = scraper.scrape("https://this-domain-does-not-exist-12345.com")

        if not result.success:
            print(f"✗ Scraping failed as expected")
            print(f"  Error: {result.error}")
            print(f"  Attempts: {result.attempts}")
            print(f"  Duration: {result.duration_seconds:.2f}s")


if __name__ == "__main__":
    example_simple_scrape()
    example_extract_data()
    example_rate_limiting()
    example_javascript_mode()
    example_error_handling()

    print("\n✓ All examples completed!")
