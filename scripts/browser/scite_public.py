"""Query Scite public assistant via Playwright (free browser automation, no BrowserAct needed).

Setup (one time):
    pip install playwright
    playwright install chromium

Usage:
    python scripts/browser/scite_public.py "DOI_OR_TITLE" [OPTIONS]

Options:
    --headed            Run with visible browser window (default: headless)

Output:
    JSON matching schemas/scite-validate.schema.json printed to stdout.

Note:
    Scite's public assistant starts a cited answer without login.
    Full citation counts and citation-context require a Scite trial or subscription.
    This script captures what is publicly visible — counts are marked unavailable
    when blocked by a paywall. Fall back to thesis-crossref-validate for free counts.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import urllib.parse


def query_scite(query: str, headed: bool) -> dict:
    try:
        from playwright.sync_api import sync_playwright, TimeoutError as PlaywrightTimeout
    except ImportError:
        raise SystemExit(
            "Playwright not installed.\n"
            "Run: pip install playwright && playwright install chromium"
        )

    search_url = "https://scite.ai/search?q=" + urllib.parse.quote_plus(query)

    result = {
        "platform": "Scite",
        "paper": {
            "title": query,
            "doi": query if query.startswith("10.") else None,
            "url": search_url,
            "citation_status": {
                "counts_available": False,
                "supporting": None,
                "contrasting": None,
                "mentioning": None,
            },
            "decision": "maybe",
            "notes": "",
        },
        "citation_context": {
            "supporting_examples": [],
            "contrasting_examples": [],
            "risk_level": "unknown",
            "recommended_use": "verify with thesis-crossref-validate for citation counts",
        },
    }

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
            body_text = page.inner_text("body")

            if "start free trial" in body_text.lower() or "sign in" in body_text.lower():
                result["paper"]["notes"] = (
                    "Scite paywall or login required for full citation counts. "
                    "Use thesis-crossref-validate for free citation data."
                )
                print(
                    "Warning: Scite requires login/trial for full data. "
                    "Returning partial result. Use --headed to log in manually.",
                    file=sys.stderr,
                )
            else:
                # Try to extract visible citation counts from page text
                supporting_match = re.search(r"(\d+)\s+supporting", body_text, re.IGNORECASE)
                contrasting_match = re.search(r"(\d+)\s+contrasting", body_text, re.IGNORECASE)
                mentioning_match = re.search(r"(\d+)\s+mentioning", body_text, re.IGNORECASE)

                if any([supporting_match, contrasting_match, mentioning_match]):
                    result["paper"]["citation_status"]["counts_available"] = True
                    result["paper"]["citation_status"]["supporting"] = (
                        int(supporting_match.group(1)) if supporting_match else None
                    )
                    result["paper"]["citation_status"]["contrasting"] = (
                        int(contrasting_match.group(1)) if contrasting_match else None
                    )
                    result["paper"]["citation_status"]["mentioning"] = (
                        int(mentioning_match.group(1)) if mentioning_match else None
                    )

                    contrasting = result["paper"]["citation_status"]["contrasting"] or 0
                    supporting = result["paper"]["citation_status"]["supporting"] or 0
                    total = supporting + contrasting
                    if total > 0:
                        ratio = contrasting / total
                        result["citation_context"]["risk_level"] = (
                            "high" if ratio > 0.3 else "moderate" if ratio > 0.1 else "low"
                        )
                    else:
                        result["citation_context"]["risk_level"] = "unknown"

        except PlaywrightTimeout:
            print("Warning: Scite page load timed out.", file=sys.stderr)
        finally:
            browser.close()

    return result


def main() -> None:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")

    parser = argparse.ArgumentParser(description="Query Scite via Playwright.")
    parser.add_argument("query", help="DOI or paper title")
    parser.add_argument("--headed", action="store_true")
    args = parser.parse_args()

    result = query_scite(args.query, args.headed)
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
