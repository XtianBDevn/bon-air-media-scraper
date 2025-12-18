"""Advanced usage examples for BAM Scraper."""

from bam_scraper import Scraper, ScraperConfig, ScraperMode
from bam_scraper.parsers import HTMLParser


def example_custom_parsing():
    """Custom HTML parsing with BeautifulSoup."""
    print("=== Custom HTML Parsing ===")

    with Scraper() as scraper:
        result = scraper.scrape("https://example.com")

        if result.success:
            parser = HTMLParser(result.page.html, result.page.url)

            # Find specific elements
            paragraphs = parser.find_all("p")
            print(f"✓ Found {len(paragraphs)} paragraphs")

            # CSS selectors
            headings = parser.select("h1, h2, h3")
            print(f"✓ Found {len(headings)} headings")

            # Get specific content
            first_heading = parser.select_one("h1")
            if first_heading:
                print(f"  First heading: {first_heading.get_text().strip()}")


def example_proxy_rotation():
    """Use proxy rotation for scraping."""
    print("\n=== Proxy Rotation ===")

    config = ScraperConfig(
        proxies=[
            "http://proxy1.example.com:8080",
            "http://proxy2.example.com:8080",
            # Add real proxies here
        ],
        rotate_proxies=True,
        use_random_user_agent=True,
    )

    # Note: This will fail without real proxies
    print("✓ Configuration created with proxy rotation")
    print("  (Add real proxies to use this feature)")


def example_adaptive_scraping():
    """Demonstrate adaptive scraping (basic → JS fallback)."""
    print("\n=== Adaptive Scraping ===")

    config = ScraperConfig(
        mode=ScraperMode.ADAPTIVE,
    )

    with Scraper(config) as scraper:
        result = scraper.scrape("https://example.com")

        if result.success:
            print(f"✓ Scraped successfully")
            print(f"  Mode used: {result.page.scraper_mode}")
            print(f"  Attempts: {result.attempts}")
            print(f"  (1 = basic worked, 2 = fell back to JS)")


def example_batch_scraping_with_results():
    """Batch scrape and collect results."""
    print("\n=== Batch Scraping with Results ===")

    urls = [
        "https://example.com",
        "https://example.org",
    ]

    config = ScraperConfig(
        extract_links=True,
        rate_limit_delay=1.0,
    )

    results = []

    with Scraper(config) as scraper:
        for url in urls:
            result = scraper.scrape(url)
            results.append({
                'url': url,
                'success': result.success,
                'title': result.page.title if result.success else None,
                'link_count': len(result.page.links) if result.success else 0,
                'duration': result.duration_seconds,
            })

    # Process results
    print(f"✓ Scraped {len(results)} URLs")
    for r in results:
        if r['success']:
            print(f"  {r['url']}: {r['title']} ({r['link_count']} links, {r['duration']:.2f}s)")


def example_seo_analysis():
    """Use scraper for SEO analysis."""
    print("\n=== SEO Analysis ===")

    config = ScraperConfig(
        extract_links=True,
        extract_images=True,
    )

    with Scraper(config) as scraper:
        result = scraper.scrape("https://example.com")

        if result.success:
            page = result.page

            # Calculate SEO metrics
            internal_links = [l for l in page.links if 'example.com' in l]
            external_links = [l for l in page.links if 'example.com' not in l]

            print("✓ SEO Analysis:")
            print(f"  Title: {page.title}")
            print(f"  Title length: {len(page.title) if page.title else 0} chars")
            print(f"  Content length: {len(page.text) if page.text else 0} chars")
            print(f"  Internal links: {len(internal_links)}")
            print(f"  External links: {len(external_links)}")
            print(f"  Images: {len(page.images)}")
            print(f"  Status code: {page.status_code}")


def example_data_extraction():
    """Extract structured data from a page."""
    print("\n=== Structured Data Extraction ===")

    with Scraper() as scraper:
        result = scraper.scrape("https://example.com")

        if result.success:
            parser = HTMLParser(result.page.html, result.page.url)

            # Extract structured data
            data = {
                'title': parser.get_title(),
                'description': None,
                'keywords': None,
            }

            # Try to get meta description
            meta_desc = parser.find("meta", attrs={"name": "description"})
            if meta_desc and meta_desc.get("content"):
                data['description'] = meta_desc["content"]

            # Try to get meta keywords
            meta_keywords = parser.find("meta", attrs={"name": "keywords"})
            if meta_keywords and meta_keywords.get("content"):
                data['keywords'] = meta_keywords["content"]

            print("✓ Extracted metadata:")
            print(f"  Title: {data['title']}")
            print(f"  Description: {data['description']}")
            print(f"  Keywords: {data['keywords']}")


def example_content_monitoring():
    """Monitor a page for changes."""
    print("\n=== Content Monitoring ===")

    import hashlib

    with Scraper() as scraper:
        result = scraper.scrape("https://example.com")

        if result.success:
            # Create hash of content
            content_hash = hashlib.md5(result.page.html.encode()).hexdigest()

            print("✓ Content snapshot created")
            print(f"  Hash: {content_hash}")
            print(f"  Timestamp: {result.page.scraped_at}")
            print(f"  (Compare this hash on future runs to detect changes)")


if __name__ == "__main__":
    example_custom_parsing()
    example_proxy_rotation()
    example_adaptive_scraping()
    example_batch_scraping_with_results()
    example_seo_analysis()
    example_data_extraction()
    example_content_monitoring()

    print("\n✓ All advanced examples completed!")
