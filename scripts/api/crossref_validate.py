"""Validate a paper's citation metadata via CrossRef and optionally Semantic Scholar.

Usage:
    python scripts/api/crossref_validate.py DOI [OPTIONS]

Options:
    --email EMAIL       Polite pool email (recommended)
    --semantic          Also fetch Semantic Scholar influential citation count

Output:
    JSON matching schemas/crossref-validate.schema.json printed to stdout.
"""
from __future__ import annotations

import argparse
import json
import sys
import urllib.parse
import urllib.request
from typing import Any

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")


CROSSREF_BASE = "https://api.crossref.org/works"
S2_BASE = "https://api.semanticscholar.org/graph/v1/paper"


def fetch_json(url: str, headers: dict[str, str] | None = None) -> dict[str, Any]:
    req = urllib.request.Request(
        url,
        headers={
            "User-Agent": "thesis-research-skills/1.0",
            **(headers or {}),
        },
    )
    with urllib.request.urlopen(req, timeout=15) as resp:
        return json.loads(resp.read().decode("utf-8"))


def assign_risk(citation_count: int | None, retracted: bool,
                influential: int | None, year: int | None) -> str:
    if retracted:
        return "high"
    if citation_count is None:
        return "unknown"
    import datetime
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


def main() -> None:
    parser = argparse.ArgumentParser(description="Validate paper via CrossRef.")
    parser.add_argument("doi", help="DOI (e.g. 10.1016/j.ijheh.2020.113629)")
    parser.add_argument("--email", default=None)
    parser.add_argument("--semantic", action="store_true", help="Also query Semantic Scholar")
    args = parser.parse_args()

    doi = args.doi.strip().lstrip("https://doi.org/")
    cr_url = f"{CROSSREF_BASE}/{urllib.parse.quote(doi, safe='')}"
    if args.email:
        cr_url += f"?mailto={urllib.parse.quote(args.email)}"

    try:
        cr_data = fetch_json(cr_url)
    except Exception as exc:
        raise SystemExit(f"CrossRef API error: {exc}") from exc

    msg = cr_data.get("message", {})
    authors = [
        " ".join(filter(None, [a.get("given"), a.get("family")]))
        for a in msg.get("author", [])
    ]
    issued = msg.get("issued", {}).get("date-parts", [[None]])[0]
    year = issued[0] if issued else None
    citation_count = msg.get("is-referenced-by-count")
    retracted = any(
        u.get("update-type") == "retraction"
        for u in msg.get("update-to", [])
    )
    journal = (msg.get("container-title") or [""])[0] or None
    publisher = msg.get("publisher")
    license_url = ((msg.get("license") or [{}])[0].get("URL")) if msg.get("license") else None

    influential = None
    if args.semantic:
        try:
            s2_url = f"{S2_BASE}/DOI:{urllib.parse.quote(doi, safe='')}"
            s2_url += "?fields=influentialCitationCount"
            s2_data = fetch_json(s2_url)
            influential = s2_data.get("influentialCitationCount")
        except Exception:
            pass  # Semantic Scholar is optional

    risk = assign_risk(citation_count, retracted, influential, year)

    output = {
        "platform": "CrossRef",
        "paper": {
            "title": msg.get("title", [""])[0] or "",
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
                "do not cite — retracted" if retracted
                else "cite as background" if risk == "low"
                else "verify before citing"
            ),
            "note": "CrossRef counts total citations only. Use thesis-scite-validate for supporting vs contrasting breakdown.",
        },
    }

    print(json.dumps(output, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
