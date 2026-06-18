"""Search Consensus using Playwright (free browser automation, no BrowserAct needed).

Setup (one time):
    pip install playwright
    playwright install chromium

Usage:
    python scripts/browser/consensus_search.py "research question" [OPTIONS]

Options:
    --headed            Run with visible browser window (default: headless)
    --max-results INT   Maximum number of papers to extract (default: 20)

Output:
    JSON matching schemas/evidence-card.schema.json printed to stdout.

Note:
    Consensus may return public results without login.
    If a CAPTCHA, login wall, or Cloudflare challenge appears, use --headed
    and complete the check manually, or use BrowserAct remote-assist instead.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import urllib.parse

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")


def search_consensus(query: str, headed: bool, max_results: int) -> dict:
    try:
        from playwright.sync_api import sync_playwright, TimeoutError as PlaywrightTimeout
    except ImportError:
        raise SystemExit(
            "Playwright not installed.\n"
            "Run: pip install playwright && playwright install chromium"
        )

    search_url = (
        "https://consensus.app/search/"
        + urllib.parse.quote_plus(query.lower().replace(" ", "-"))
        + "/"
    )

    papers = []

    with sync_playwright() as pw:
        browser = pw.chromium.launch(headless=not headed, args=["--no-sandbox"])
        context = browser.new_context(
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                       "(KHTML, like Gecko) Chrome/125.0.0.0 Safari/537.36"
        )
        page = context.new_page()

        try:
            page.goto(search_url, wait_until="domcontentloaded", timeout=30000)
            page.wait_for_timeout(3000)

            content = page.content()

            # Detect blocking
            if any(phrase in content.lower() for phrase in ["sign in", "sign up", "captcha", "challenge"]):
                print(
                    "Warning: Consensus is showing a login/CAPTCHA challenge. "
                    "Run with --headed to complete it manually.",
                    file=sys.stderr,
                )

            # Extract paper cards from DOM
            # Consensus renders paper titles in anchor tags inside result cards
            cards = page.query_selector_all("[data-testid='paper-card'], .paper-card, article")
            if not cards:
                # Fallback: try to extract from text if DOM selectors changed
                cards = page.query_selector_all("h3, h4")

            for card in cards[:max_results]:
                title = card.inner_text().strip()
                if not title or len(title) < 10:
                    continue

                # Try to get year and authors from nearby elements
                parent = card.evaluate_handle("el => el.closest('article') || el.parentElement")
                parent_text = parent.evaluate("el => el ? el.innerText : ''") if parent else ""

                year_match = re.search(r"\b(19|20)\d{2}\b", parent_text)
                year = int(year_match.group()) if year_match else None

                papers.append({
                    "title": title,
                    "authors": [],
                    "year": year,
                    "doi": None,
                    "url": None,
                    "claims": [],
                    "methods": [],
                    "limitations": [],
                    "decision": "maybe",
                    "notes": "Extracted from Consensus via Playwright. Verify DOI and authors manually.",
                })

            # If DOM selectors failed, try network interception approach note
            if not papers:
                print(
                    "Warning: Could not extract paper cards from Consensus DOM. "
                    "Selectors may have changed. Consider using thesis-openalex-search instead.",
                    file=sys.stderr,
                )

        except PlaywrightTimeout:
            print("Warning: Consensus page load timed out.", file=sys.stderr)
        finally:
            browser.close()

    return {
        "query": query,
        "platform": "Consensus",
        "source": "Playwright browser automation",
        "summary": None,
        "papers": papers,
        "gaps": [
            "DOI and full author list need manual verification.",
            "Playwright extraction depends on Consensus DOM structure — revalidate after site updates.",
            "For stable structured data, use thesis-openalex-search instead.",
        ],
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Search Consensus via Playwright.")
    parser.add_argument("query", help="Research question")
    parser.add_argument("--headed", action="store_true")
    parser.add_argument("--max-results", type=int, default=20)
    args = parser.parse_args()

    result = search_consensus(args.query, args.headed, args.max_results)
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
