"""Unpaywall open-access lookup and paper enrichment for ResearchPilot."""
from __future__ import annotations

import sys
import urllib.parse
from typing import Any

from researchpilot.common import clean_doi, default_email, fetch_json

UNPAYWALL_BASE = "https://api.unpaywall.org/v2"


def lookup_open_access(
    raw_doi: str,
    email: str | None = None,
    use_cache: bool = True,
) -> dict[str, Any]:
    """Look up open-access availability for a DOI via the Unpaywall API."""
    resolved_email = default_email(email)
    if not resolved_email:
        raise ValueError(
            "Unpaywall requires an email (--email or RESEARCHPILOT_EMAIL)."
        )

    doi = clean_doi(raw_doi)
    if not doi:
        raise ValueError("Invalid or empty DOI.")

    url = (
        f"{UNPAYWALL_BASE}/{urllib.parse.quote(doi, safe='')}"
        f"?email={urllib.parse.quote(resolved_email)}"
    )
    data = fetch_json(url, use_cache=use_cache)
    best = data.get("best_oa_location") or {}

    return {
        "platform": "Unpaywall",
        "doi": doi,
        "is_oa": bool(data.get("is_oa")),
        "oa_status": data.get("oa_status"),
        "best_pdf_url": best.get("url_for_pdf"),
        "best_landing_url": best.get("url_for_landing_page") or best.get("url"),
        "license": best.get("license"),
        "journal_name": data.get("journal_name"),
        "title": data.get("title"),
    }


def enrich_open_access(
    data: dict[str, Any],
    email: str | None = None,
    use_cache: bool = True,
) -> dict[str, Any]:
    """Enrich papers in an evidence-card dict with Unpaywall open-access URLs."""
    resolved_email = default_email(email)
    if not resolved_email:
        raise ValueError(
            "Unpaywall requires an email (--email or RESEARCHPILOT_EMAIL)."
        )

    for paper in data.get("papers", []):
        if paper.get("open_access_url"):
            continue
        doi = clean_doi(paper.get("doi"))
        if not doi:
            continue

        try:
            oa = lookup_open_access(doi, email=resolved_email, use_cache=use_cache)
        except Exception as exc:
            print(
                f"Warning: Unpaywall lookup failed for {doi}: {exc}",
                file=sys.stderr,
            )
            continue

        oa_url = oa.get("best_pdf_url") or oa.get("best_landing_url")
        if oa_url:
            paper["open_access_url"] = oa_url
        if oa.get("oa_status") is not None:
            paper["oa_status"] = oa["oa_status"]

    return data
