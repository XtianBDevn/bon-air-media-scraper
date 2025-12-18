"""Examples of how agents can use BAM Scraper."""

from typing import Dict, List, Optional
from bam_scraper import Scraper, ScraperConfig, ScraperMode


class AgentScraperInterface:
    """Simple interface for AI agents to use the scraper."""

    def __init__(self):
        self.config = ScraperConfig(
            mode=ScraperMode.ADAPTIVE,
            rate_limit_delay=1.5,
            use_random_user_agent=True,
        )

    def scrape_url(self, url: str) -> Dict:
        """
        Scrape a URL and return simplified results.

        Args:
            url: The URL to scrape

        Returns:
            Dictionary with success status and extracted data
        """
        with Scraper(self.config) as scraper:
            result = scraper.scrape(url)

            return {
                'success': result.success,
                'url': url,
                'title': result.page.title if result.success else None,
                'content': result.page.text if result.success else None,
                'status_code': result.page.status_code if result.success else None,
                'error': result.error,
            }

    def scrape_multiple(self, urls: List[str]) -> List[Dict]:
        """
        Scrape multiple URLs.

        Args:
            urls: List of URLs to scrape

        Returns:
            List of result dictionaries
        """
        results = []

        with Scraper(self.config) as scraper:
            for url in urls:
                result = scraper.scrape(url)

                results.append({
                    'success': result.success,
                    'url': url,
                    'title': result.page.title if result.success else None,
                    'error': result.error,
                })

        return results

    def extract_links(self, url: str) -> List[str]:
        """
        Extract all links from a URL.

        Args:
            url: The URL to scrape

        Returns:
            List of links found on the page
        """
        config = ScraperConfig(
            mode=ScraperMode.ADAPTIVE,
            extract_links=True,
        )

        with Scraper(config) as scraper:
            result = scraper.scrape(url)

            if result.success:
                return result.page.links

        return []

    def get_page_summary(self, url: str) -> Optional[Dict]:
        """
        Get a comprehensive summary of a page.

        Args:
            url: The URL to scrape

        Returns:
            Dictionary with page summary or None if failed
        """
        config = ScraperConfig(
            mode=ScraperMode.ADAPTIVE,
            extract_links=True,
            extract_images=True,
        )

        with Scraper(config) as scraper:
            result = scraper.scrape(url)

            if not result.success:
                return None

            page = result.page

            return {
                'url': url,
                'title': page.title,
                'content_preview': page.text[:500] if page.text else None,
                'word_count': len(page.text.split()) if page.text else 0,
                'link_count': len(page.links),
                'image_count': len(page.images),
                'status_code': page.status_code,
                'scraped_at': page.scraped_at.isoformat(),
            }


# Example usage by agents
def agent_task_competitor_research():
    """Example: Agent researching competitor websites."""
    print("=== Agent Task: Competitor Research ===")

    interface = AgentScraperInterface()

    competitors = [
        "https://example.com",
        "https://example.org",
    ]

    print("Agent: Analyzing competitor websites...")

    results = interface.scrape_multiple(competitors)

    for result in results:
        if result['success']:
            print(f"✓ {result['url']}")
            print(f"  Title: {result['title']}")
        else:
            print(f"✗ {result['url']}: {result['error']}")


def agent_task_content_aggregation():
    """Example: Agent aggregating content for a SaaS product."""
    print("\n=== Agent Task: Content Aggregation ===")

    interface = AgentScraperInterface()

    print("Agent: Gathering content from source...")

    summary = interface.get_page_summary("https://example.com")

    if summary:
        print("✓ Content aggregated successfully")
        print(f"  Title: {summary['title']}")
        print(f"  Words: {summary['word_count']}")
        print(f"  Links: {summary['link_count']}")
        print(f"  Images: {summary['image_count']}")
    else:
        print("✗ Failed to aggregate content")


def agent_task_link_discovery():
    """Example: Agent discovering related pages via links."""
    print("\n=== Agent Task: Link Discovery ===")

    interface = AgentScraperInterface()

    print("Agent: Discovering links from starting page...")

    links = interface.extract_links("https://example.com")

    print(f"✓ Found {len(links)} links")
    print("  First 5 links:")
    for link in links[:5]:
        print(f"    - {link}")


def agent_task_data_collection():
    """Example: Agent collecting data for analysis."""
    print("\n=== Agent Task: Data Collection ===")

    interface = AgentScraperInterface()

    pages_to_analyze = [
        "https://example.com",
        "https://example.org",
    ]

    print("Agent: Collecting data from multiple sources...")

    data = []
    for url in pages_to_analyze:
        result = interface.scrape_url(url)

        if result['success']:
            data.append({
                'source': url,
                'title': result['title'],
                'content_length': len(result['content']) if result['content'] else 0,
            })

    print(f"✓ Collected data from {len(data)} sources")
    for item in data:
        print(f"  {item['source']}: {item['content_length']} chars")


if __name__ == "__main__":
    print("BAM Scraper - Agent Integration Examples\n")

    agent_task_competitor_research()
    agent_task_content_aggregation()
    agent_task_link_discovery()
    agent_task_data_collection()

    print("\n✓ All agent integration examples completed!")
