#!/usr/bin/env python3
"""Scrape standishalexander.com and export structured data to ~/Desktop/scraper-data.

Outputs:
- master.json (all datasets)
- navigation.csv
- services.csv
- testimonials.csv
- faqs.csv
- links.csv

Notes
- This is a heuristic scraper (site-specific structure may vary). If fields come back empty,
  we can tune the CSS/structure rules after inspecting the HTML.
"""

from __future__ import annotations

import csv
import json
import re
from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Iterable, Optional
from urllib.parse import urljoin, urlparse

from bs4 import BeautifulSoup
from playwright.sync_api import sync_playwright


START_URL = "https://www.standishalexander.com/"
MAX_PAGES = 80  # safety limit


@dataclass(frozen=True)
class NavItem:
    text: str
    url: str


@dataclass(frozen=True)
class ServiceItem:
    title: str
    description: str
    url: str
    source_url: str


@dataclass(frozen=True)
class Testimonial:
    name: str
    stars: Optional[int]
    body: str
    source_url: str


@dataclass(frozen=True)
class FAQItem:
    question: str
    answer: str
    source_url: str


@dataclass(frozen=True)
class LinkItem:
    url: str
    source_url: str


def _norm_abs_url(base_url: str, href: str) -> Optional[str]:
    if not href:
        return None
    href = href.strip()
    if href.startswith("mailto:") or href.startswith("tel:") or href.startswith("javascript:"):
        return None
    abs_url = urljoin(base_url, href)
    abs_url = abs_url.split("#", 1)[0]
    # drop URL params that can explode cardinality
    p = urlparse(abs_url)
    if not p.scheme.startswith("http"):
        return None
    return p._replace(query="").geturl()


def _is_internal(url: str, netloc: str) -> bool:
    try:
        return urlparse(url).netloc == netloc
    except Exception:
        return False


def _clean_text(s: str) -> str:
    s = re.sub(r"\s+", " ", (s or "").strip())
    return s


def _unique_by_key(items: Iterable, key_fn):
    seen = set()
    out = []
    for it in items:
        k = key_fn(it)
        if k in seen:
            continue
        seen.add(k)
        out.append(it)
    return out


def _count_stars(node) -> Optional[int]:
    """Best-effort star detection."""
    text = node.get_text(" ", strip=True)
    # literal stars in text
    if "★" in text:
        return min(text.count("★"), 5)

    # common SVG/icon patterns
    svgs = node.select("svg")
    star_svgs = [s for s in svgs if (s.get("aria-label") and "star" in s.get("aria-label").lower())]
    if star_svgs:
        return min(len(star_svgs), 5)

    # aria-label e.g. "5 stars"
    for el in node.select("[aria-label]"):
        aria = (el.get("aria-label") or "").lower()
        m = re.search(r"(\d)\s*star", aria)
        if m:
            try:
                return int(m.group(1))
            except Exception:
                pass

    return None


def extract_nav(soup: BeautifulSoup, base_url: str) -> list[NavItem]:
    candidates = []

    # Prefer header/nav; fallback to any nav.
    nav_roots = soup.select("header nav") or soup.select("nav")
    for nav in nav_roots:
        for a in nav.select("a[href]"):
            text = _clean_text(a.get_text(" ", strip=True))
            if not text or len(text) > 80:
                continue
            abs_url = _norm_abs_url(base_url, a.get("href", ""))
            if not abs_url:
                continue
            candidates.append(NavItem(text=text, url=abs_url))

    # Filter obvious duplicates and junk
    def is_junk(t: str) -> bool:
        t_l = t.lower()
        return t_l in {"facebook", "instagram", "linkedin", "twitter", "x", "privacy", "terms"}

    candidates = [c for c in candidates if not is_junk(c.text)]
    return _unique_by_key(candidates, key_fn=lambda x: (x.text.lower(), x.url))


def _sectionish_nodes(soup: BeautifulSoup, keywords: list[str]):
    kws = [k.lower() for k in keywords]
    out = []
    for sel in ["section", "div", "main"]:
        for el in soup.select(sel):
            blob = " ".join(
                [
                    (el.get("id") or ""),
                    " ".join(el.get("class", []) or []),
                    _clean_text(el.get_text(" ", strip=True))[:200],
                ]
            ).lower()
            if any(k in blob for k in kws):
                out.append(el)
    return out


def extract_services(soup: BeautifulSoup, base_url: str, source_url: str) -> list[ServiceItem]:
    items: list[ServiceItem] = []

    # Look for explicit "services" sections; otherwise, fall back to card-like groups.
    sections = _sectionish_nodes(soup, ["service", "services", "what we do"]) or [soup]

    for sec in sections:
        # Common card patterns
        cards = sec.select("article, .card, .service, [class*='service'], li")
        if not cards:
            cards = sec.select("div")

        for c in cards:
            title_el = c.select_one("h1,h2,h3,h4,strong")
            if not title_el:
                continue
            title = _clean_text(title_el.get_text(" ", strip=True))
            if not title or len(title) > 120:
                continue

            # description: first p after title, or the card text minus title
            desc = ""
            p = c.select_one("p")
            if p:
                desc = _clean_text(p.get_text(" ", strip=True))

            link_el = c.select_one("a[href]")
            url = ""
            if link_el:
                abs_url = _norm_abs_url(base_url, link_el.get("href", ""))
                if abs_url:
                    url = abs_url

            # basic sanity: avoid capturing headings that are obviously nav/footer
            if title.lower() in {"services", "service", "our services"}:
                continue
            items.append(ServiceItem(title=title, description=desc, url=url, source_url=source_url))

    # De-dup by title+url
    items = _unique_by_key(items, key_fn=lambda x: (x.title.lower(), x.url))

    # Keep the ones that look like actual services (have a link or a description)
    items = [i for i in items if i.url or len(i.description) >= 20]
    return items


def extract_testimonials(soup: BeautifulSoup, source_url: str) -> list[Testimonial]:
    items: list[Testimonial] = []

    sections = _sectionish_nodes(soup, ["testimonial", "testimonials", "reviews", "review"]) or []

    for sec in sections:
        cards = sec.select("article, .card, [class*='testimonial'], [class*='review'], li, div")
        for c in cards:
            body_el = c.select_one("p, blockquote")
            if not body_el:
                continue
            body = _clean_text(body_el.get_text(" ", strip=True))
            if len(body) < 20:
                continue

            # name: try heading/strong near the body
            name_el = c.select_one("h1,h2,h3,h4,strong")
            name = _clean_text(name_el.get_text(" ", strip=True)) if name_el else ""

            stars = _count_stars(c)
            items.append(Testimonial(name=name, stars=stars, body=body, source_url=source_url))

    items = _unique_by_key(items, key_fn=lambda x: (x.name.lower(), x.body[:80].lower(), x.stars))
    return items


def extract_faqs(soup: BeautifulSoup, source_url: str) -> list[FAQItem]:
    items: list[FAQItem] = []

    # Best case: <details><summary>
    for d in soup.select("details"):
        q_el = d.select_one("summary")
        if not q_el:
            continue
        question = _clean_text(q_el.get_text(" ", strip=True))
        answer = _clean_text(d.get_text(" ", strip=True).replace(question, "", 1))
        if question and len(answer) >= 5:
            items.append(FAQItem(question=question, answer=answer, source_url=source_url))

    # Fallback: sections with FAQ keywords and Q/A-ish headings
    if not items:
        sections = _sectionish_nodes(soup, ["faq", "frequently asked"]) or []
        for sec in sections:
            # heuristic: h3/h4 as questions, next sibling p as answer
            for q in sec.select("h2,h3,h4"):
                question = _clean_text(q.get_text(" ", strip=True))
                if not question or len(question) > 140:
                    continue

                ans = ""
                sib = q.find_next_sibling()
                if sib:
                    ans = _clean_text(sib.get_text(" ", strip=True))
                if len(ans) >= 5:
                    items.append(FAQItem(question=question, answer=ans, source_url=source_url))

    items = _unique_by_key(items, key_fn=lambda x: (x.question.lower(), x.answer[:80].lower()))
    return items


def write_csv(path: Path, rows: list[dict], fieldnames: list[str]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fieldnames)
        w.writeheader()
        for r in rows:
            w.writerow({k: r.get(k, "") for k in fieldnames})


def main() -> None:
    out_dir = Path.home() / "Desktop" / "scraper-data"
    out_dir.mkdir(parents=True, exist_ok=True)

    start = datetime.now(timezone.utc).isoformat()
    netloc = urlparse(START_URL).netloc

    queue: list[str] = [START_URL]
    seen: set[str] = set()

    nav: list[NavItem] = []
    services: list[ServiceItem] = []
    testimonials: list[Testimonial] = []
    faqs: list[FAQItem] = []
    links: list[LinkItem] = []

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()

        while queue and len(seen) < MAX_PAGES:
            url = queue.pop(0)
            if url in seen:
                continue
            seen.add(url)

            print(f"[{len(seen)}/{MAX_PAGES}] {url}")

            try:
                page.goto(url, wait_until="networkidle", timeout=60000)
            except Exception:
                # try lighter wait if networkidle fails
                page.goto(url, wait_until="domcontentloaded", timeout=60000)

            html = page.content()
            soup = BeautifulSoup(html, "lxml")

            # Extract structured content
            if url == START_URL:
                nav.extend(extract_nav(soup, base_url=url))

            services.extend(extract_services(soup, base_url=url, source_url=url))
            testimonials.extend(extract_testimonials(soup, source_url=url))
            faqs.extend(extract_faqs(soup, source_url=url))

            # Extract and enqueue internal links
            for a in soup.select("a[href]"):
                abs_url = _norm_abs_url(url, a.get("href", ""))
                if not abs_url:
                    continue
                if not _is_internal(abs_url, netloc):
                    continue

                links.append(LinkItem(url=abs_url, source_url=url))

                if abs_url not in seen and abs_url not in queue and len(seen) + len(queue) < MAX_PAGES:
                    queue.append(abs_url)

        browser.close()

    # De-dupe
    nav = _unique_by_key(nav, key_fn=lambda x: (x.text.lower(), x.url))
    services = _unique_by_key(services, key_fn=lambda x: (x.title.lower(), x.url, x.source_url))
    testimonials = _unique_by_key(testimonials, key_fn=lambda x: (x.name.lower(), x.body[:80].lower(), x.stars, x.source_url))
    faqs = _unique_by_key(faqs, key_fn=lambda x: (x.question.lower(), x.answer[:80].lower(), x.source_url))
    links = _unique_by_key(links, key_fn=lambda x: (x.url, x.source_url))

    payload = {
        "meta": {
            "start_url": START_URL,
            "crawled_pages": len(seen),
            "generated_at": start,
        },
        "navigation": [asdict(x) for x in nav],
        "services": [asdict(x) for x in services],
        "testimonials": [asdict(x) for x in testimonials],
        "faqs": [asdict(x) for x in faqs],
        "links": [asdict(x) for x in links],
    }

    (out_dir / "master.json").write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")

    write_csv(
        out_dir / "navigation.csv",
        rows=[asdict(x) for x in nav],
        fieldnames=["text", "url"],
    )
    write_csv(
        out_dir / "services.csv",
        rows=[asdict(x) for x in services],
        fieldnames=["title", "description", "url", "source_url"],
    )
    write_csv(
        out_dir / "testimonials.csv",
        rows=[asdict(x) for x in testimonials],
        fieldnames=["name", "stars", "body", "source_url"],
    )
    write_csv(
        out_dir / "faqs.csv",
        rows=[asdict(x) for x in faqs],
        fieldnames=["question", "answer", "source_url"],
    )
    write_csv(
        out_dir / "links.csv",
        rows=[asdict(x) for x in links],
        fieldnames=["url", "source_url"],
    )

    print(f"\nWrote outputs to: {out_dir}")


if __name__ == "__main__":
    main()
