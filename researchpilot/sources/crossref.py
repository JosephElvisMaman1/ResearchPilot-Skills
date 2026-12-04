"""CrossRef and Semantic Scholar citation metadata validation connector (stdlib only)."""
from __future__ import annotations

import datetime
import sys
import urllib.parse
from typing import Any, Callable

from researchpilot.common import clean_doi, default_email, fetch_json

CROSSREF_BASE = "https://api.crossref.org/works"
S2_BASE = "https://api.semanticscholar.org/graph/v1/paper"


def assign_risk(
    citation_count: int | None,
    retracted: bool,
    influential: int | None,
    year: int | None,
) -> str:
    """Assign citation risk level (low, moderate, high, or unknown)."""
    if retracted:
        return "high"
    if citation_count is None:
        return "unknown"
    current_year = datetime.date.today().year
    age = current_year - (year or current_year)
    if citation_count == 0 and age > 3:
        return "high"
    if citation_count == 0 and age <= 2:
        return "unknown"
    if influential is not None and influential >= 5:
        return "low"
    if citation_count >= 20:
        return "low"
    if citation_count >= 5:
        return "moderate"
    return "moderate"


def validate_doi(
    raw_doi: str,
    email: str | None = None,
    semantic: bool = False,
    use_cache: bool = True,
    fetcher: Callable[..., dict[str, Any]] | None = None,
) -> dict[str, Any]:
    """Validate a DOI via CrossRef and optionally Semantic Scholar."""
    doi = clean_doi(raw_doi)
    if not doi:
        raise ValueError("Invalid or empty DOI.")

    resolved_email = default_email(email)
    cr_url = f"{CROSSREF_BASE}/{urllib.parse.quote(doi, safe='')}"
    if resolved_email:
        cr_url += f"?mailto={urllib.parse.quote(resolved_email)}"

    fetch = fetcher or fetch_json
    cr_data = fetch(cr_url, use_cache=use_cache)
    msg = cr_data.get("message", {})
    authors = [
        name
        for a in (msg.get("author") or [])
        if (name := " ".join(filter(None, [a.get("given"), a.get("family")])))
    ]
    issued = (msg.get("issued") or {}).get("date-parts", [[None]])[0]
    year = issued[0] if issued else None
    citation_count = msg.get("is-referenced-by-count")
    retracted = any(
        u.get("update-type") == "retraction"
        for u in (msg.get("update-to") or [])
    )
    journal = (msg.get("container-title") or [""])[0] or None
    publisher = msg.get("publisher")
    license_url = ((msg.get("license") or [{}])[0].get("URL")) if msg.get("license") else None

    influential = None
    if semantic:
        try:
            s2_url = f"{S2_BASE}/DOI:{urllib.parse.quote(doi, safe='')}"
            s2_url += "?fields=influentialCitationCount"
            s2_data = fetch(s2_url, use_cache=use_cache)
            influential = s2_data.get("influentialCitationCount")
        except Exception as exc:
            print(f"Warning: Semantic Scholar lookup failed for {doi}: {exc}", file=sys.stderr)

    risk = assign_risk(citation_count, retracted, influential, year)

    return {
        "platform": "CrossRef",
        "paper": {
            "title": (msg.get("title") or [""])[0] or "Untitled",
            "authors": authors,
            "year": year,
            "doi": doi,
            "url": f"https://doi.org/{doi}",
            "citation_status": {
                "counts_available": citation_count is not None,
                "supporting": None,
                "contrasting": None,
                "mentioning": citation_count,
            },
            "decision": "reject" if retracted else "maybe",
            "notes": "retracted — do not cite" if retracted else "",
        },
        "crossref_metadata": {
            "publisher": publisher,
            "journal": journal,
            "license": license_url,
            "retracted": retracted,
            "influential_citations": influential,
        },
        "citation_context": {
            "risk_level": risk,
            "recommended_use": (
                "do not cite — retracted"
                if retracted
                else "cite as background"
                if risk == "low"
                else "verify before citing"
            ),
            "note": "CrossRef counts total citations only. Use thesis-scite-validate for supporting vs contrasting breakdown.",
        },
    }


def enrich_papers_json(
    data: dict[str, Any],
    email: str | None = None,
    semantic: bool = False,
    use_cache: bool = True,
    fetcher: Callable[..., dict[str, Any]] | None = None,
) -> dict[str, Any]:
    """Enrich all papers with DOIs in a ResearchPilot evidence JSON payload."""
    resolved_email = default_email(email)
    for paper in data.get("papers", []):
        doi = clean_doi(paper.get("doi"))
        if not doi:
            continue
        try:
            res = validate_doi(
                doi,
                email=resolved_email,
                semantic=semantic,
                use_cache=use_cache,
                fetcher=fetcher,
            )
        except Exception as exc:
            print(f"Warning: CrossRef validation failed for {doi}: {exc}", file=sys.stderr)
            continue
        paper["citation_status"] = res["paper"]["citation_status"]
        paper["crossref_metadata"] = res["crossref_metadata"]
        paper["citation_context"] = res["citation_context"]
        if res["crossref_metadata"]["retracted"]:
            paper["decision"] = "reject"
            paper["notes"] = "retracted — do not cite"
    return data
