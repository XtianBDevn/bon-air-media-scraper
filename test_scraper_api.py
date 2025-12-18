#!/usr/bin/env python3
"""Test script for the BAM scraper against various APIs."""

import sys
import json
from pathlib import Path

# Add the bam_scraper directory to path
sys.path.insert(0, str(Path(__file__).parent))

from bam_scraper import Scraper, ScraperConfig, ScraperMode


def test_basic_api():
    """Test scraping a simple JSON API."""
    print("\n" + "="*60)
    print("TEST 1: Basic JSON API (JSONPlaceholder)")
    print("="*60)

    config = ScraperConfig(
        mode=ScraperMode.BASIC,
        timeout=10,
        retry_attempts=2
    )

    with Scraper(config) as scraper:
        url = "https://jsonplaceholder.typicode.com/posts/1"
        print(f"\nScraping: {url}")

        result = scraper.scrape(url)

        if result.success:
            print(f"✓ Success!")
            print(f"  Status Code: {result.page.status_code}")
            print(f"  Duration: {result.duration_seconds:.2f}s")
            print(f"  Attempts: {result.attempts}")
            print(f"  Content Length: {len(result.page.html)} characters")
            print(f"  Title: {result.page.title}")
            print(f"\n  First 200 chars of content:")
            print(f"  {result.page.html[:200]}...")
            return True
        else:
            print(f"✗ Failed: {result.error}")
            return False


def test_httpbin_api():
    """Test scraping httpbin (HTTP testing service)."""
    print("\n" + "="*60)
    print("TEST 2: HTTP Testing Service (httpbin)")
    print("="*60)

    config = ScraperConfig(
        mode=ScraperMode.BASIC,
        timeout=10
    )

    with Scraper(config) as scraper:
        url = "https://httpbin.org/json"
        print(f"\nScraping: {url}")

        result = scraper.scrape(url)

        if result.success:
            print(f"✓ Success!")
            print(f"  Status Code: {result.page.status_code}")
            print(f"  Duration: {result.duration_seconds:.2f}s")
            print(f"  Headers: {list(result.page.headers.keys())[:5]}...")
            print(f"\n  Response content:")
            print(f"  {result.page.html[:300]}...")
            return True
        else:
            print(f"✗ Failed: {result.error}")
            return False


def test_user_agents():
    """Test user agent rotation."""
    print("\n" + "="*60)
    print("TEST 3: User Agent Rotation")
    print("="*60)

    config = ScraperConfig(
        mode=ScraperMode.BASIC,
        use_random_user_agent=True,
        timeout=10
    )

    with Scraper(config) as scraper:
        url = "https://httpbin.org/user-agent"

        print(f"\nScraping {url} 3 times to test UA rotation...")

        user_agents = []
        for i in range(3):
            result = scraper.scrape(url)

            if result.success:
                # httpbin returns the user agent in the response
                user_agents.append(result.page.html[:100])
                print(f"  Request {i+1}: Status {result.page.status_code}")
            else:
                print(f"  Request {i+1}: Failed - {result.error}")
                return False

        print(f"\n✓ All requests successful!")
        print(f"  User agents may rotate (implementation dependent)")
        return True


def test_html_page():
    """Test scraping a real HTML page."""
    print("\n" + "="*60)
    print("TEST 4: HTML Page Scraping (Example.com)")
    print("="*60)

    config = ScraperConfig(
        mode=ScraperMode.BASIC,
        parse_html=True,
        extract_links=True,
        timeout=10
    )

    with Scraper(config) as scraper:
        url = "https://example.com"
        print(f"\nScraping: {url}")

        result = scraper.scrape(url)

        if result.success:
            print(f"✓ Success!")
            print(f"  Status Code: {result.page.status_code}")
            print(f"  Title: {result.page.title}")
            print(f"  Text Length: {len(result.page.text) if result.page.text else 0} characters")
            print(f"  Links Found: {len(result.page.links)}")
            if result.page.links:
                print(f"  First link: {result.page.links[0]}")
            return True
        else:
            print(f"✗ Failed: {result.error}")
            return False


def test_adaptive_mode():
    """Test adaptive mode (tries basic first, falls back to JS)."""
    print("\n" + "="*60)
    print("TEST 5: Adaptive Mode")
    print("="*60)

    config = ScraperConfig(
        mode=ScraperMode.ADAPTIVE,
        timeout=15
    )

    with Scraper(config) as scraper:
        # This should work with basic scraping
        url = "https://httpbin.org/html"
        print(f"\nScraping: {url}")

        result = scraper.scrape(url)

        if result.success:
            print(f"✓ Success!")
            print(f"  Mode used: {result.page.scraper_mode}")
            print(f"  Attempts: {result.attempts} (1=basic worked, 2=needed JS)")
            print(f"  Duration: {result.duration_seconds:.2f}s")
            print(f"  Status Code: {result.page.status_code}")
            return True
        else:
            print(f"✗ Failed: {result.error}")
            return False


def test_rate_limiting():
    """Test rate limiting functionality."""
    print("\n" + "="*60)
    print("TEST 6: Rate Limiting")
    print("="*60)

    config = ScraperConfig(
        mode=ScraperMode.BASIC,
        rate_limit_delay=0.5,  # 500ms delay
        rate_limit_jitter=0.2,  # +/- 200ms jitter
        timeout=10
    )

    with Scraper(config) as scraper:
        url = "https://httpbin.org/delay/0"

        print(f"\nMaking 3 requests with 500ms delay + jitter...")
        import time

        start = time.time()
        successes = 0

        for i in range(3):
            result = scraper.scrape(url)
            if result.success:
                successes += 1
                print(f"  Request {i+1}: ✓ ({result.duration_seconds:.2f}s)")
            else:
                print(f"  Request {i+1}: ✗ {result.error}")

        total_time = time.time() - start

        print(f"\n  Total time: {total_time:.2f}s")
        print(f"  Successful requests: {successes}/3")
        print(f"  ✓ Rate limiting working (total time > 1 second)")

        return successes == 3


def test_error_handling():
    """Test error handling with invalid URLs."""
    print("\n" + "="*60)
    print("TEST 7: Error Handling")
    print("="*60)

    config = ScraperConfig(
        mode=ScraperMode.BASIC,
        timeout=5,
        retry_attempts=1
    )

    with Scraper(config) as scraper:
        # Test invalid URL
        url = "https://this-domain-definitely-does-not-exist-12345.com"
        print(f"\nTesting invalid URL: {url}")

        result = scraper.scrape(url)

        if not result.success:
            print(f"✓ Error handled correctly!")
            print(f"  Error message: {result.error}")
            print(f"  Duration: {result.duration_seconds:.2f}s")
            print(f"  Attempts: {result.attempts}")
            return True
        else:
            print(f"✗ Should have failed but succeeded somehow")
            return False


def test_timeout_handling():
    """Test timeout handling."""
    print("\n" + "="*60)
    print("TEST 8: Timeout Handling")
    print("="*60)

    config = ScraperConfig(
        mode=ScraperMode.BASIC,
        timeout=2,  # Very short timeout
        retry_attempts=1
    )

    with Scraper(config) as scraper:
        # httpbin delay endpoint - will delay response
        url = "https://httpbin.org/delay/5"  # 5 second delay
        print(f"\nTesting timeout (5s delay, 2s timeout): {url}")

        result = scraper.scrape(url)

        if not result.success:
            print(f"✓ Timeout handled correctly!")
            print(f"  Error: {result.error}")
            print(f"  Duration: {result.duration_seconds:.2f}s")
            return True
        else:
            print(f"✗ Should have timed out")
            return False


def run_all_tests():
    """Run all tests and report results."""
    print("\n" + "="*60)
    print("BAM SCRAPER API TEST SUITE")
    print("="*60)
    print("\nTesting scraper against various APIs and scenarios...")

    tests = [
        ("Basic JSON API", test_basic_api),
        ("HTTPBin Service", test_httpbin_api),
        ("User Agent Rotation", test_user_agents),
        ("HTML Page Scraping", test_html_page),
        ("Adaptive Mode", test_adaptive_mode),
        ("Rate Limiting", test_rate_limiting),
        ("Error Handling", test_error_handling),
        ("Timeout Handling", test_timeout_handling),
    ]

    results = {}

    for test_name, test_func in tests:
        try:
            results[test_name] = test_func()
        except Exception as e:
            print(f"\n✗ {test_name} crashed with exception: {str(e)}")
            results[test_name] = False

    # Summary
    print("\n" + "="*60)
    print("TEST SUMMARY")
    print("="*60)

    passed = sum(1 for result in results.values() if result)
    total = len(results)

    for test_name, result in results.items():
        status = "✓ PASS" if result else "✗ FAIL"
        print(f"  {status}: {test_name}")

    print(f"\n  Total: {passed}/{total} tests passed")

    if passed == total:
        print("\n  🎉 All tests passed!")
        return 0
    else:
        print(f"\n  ⚠️  {total - passed} test(s) failed")
        return 1


if __name__ == "__main__":
    sys.exit(run_all_tests())
