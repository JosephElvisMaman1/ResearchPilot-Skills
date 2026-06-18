"""Search OpenAlex for academic papers and return normalized evidence cards.

Usage:
    python scripts/api/openalex_search.py "research question" [OPTIONS]

Options:
    --year-from INT     Minimum publication year (default: 2000)
    --per-page INT      Results per page (default: 20, max: 200)
    --sort FIELD        Sort field: cited_by_count (default) or publication_date
    --open-access       Filter to open access papers only
    --email EMAIL       Polite pool email for higher rate limits (recommended)

Output:
    JSON matching schemas/openalex-search.schema.json printed to stdout.
"""
from __future__ import annotations

import argparse
import json
import sys
import urllib.parse
import urllib.request
from typing import Any

# Force UTF-8 output on Windows
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")


BASE_URL = "https://api.openalex.org/works"


def reconstruct_abstract(inverted_index: dict[str, list[int]] | None) -> str | None:
    if not inverted_index:
        return None
    positions: dict[int, str] = {}
    for word, pos_list in inverted_index.items():
        for pos in pos_list:
            positions[pos] = word
    return " ".join(positions[i] for i in sorted(positions))


def fetch_json(url: str) -> dict[str, Any]:
    req = urllib.request.Request(url, headers={"User-Agent": "thesis-research-skills/1.0"})
    with urllib.request.urlopen(req, timeout=15) as resp:
        return json.loads(resp.read().decode("utf-8"))


def build_url(query: str, year_from: int, per_page: int, sort: str,
              open_access: bool, email: str | None) -> str:
    filters = [f"publication_year:>{year_from}", "type:article"]
    if open_access:
        filters.append("is_oa:true")

    params: dict[str, str] = {
        "search": query,
        "filter": ",".join(filters),
        "sort": f"{sort}:desc",
        "per-page": str(per_page),
        "select": ",".join([
            "id", "doi", "title", "authorships", "publication_year",
            "abstract_inverted_index", "cited_by_count", "concepts",
            "open_access",
        ]),
    }
    if email:
        params["mailto"] = email

    return BASE_URL + "?" + urllib.parse.urlencode(params)


def normalize_paper(item: dict[str, Any]) -> dict[str, Any]:
    authors = [
        a["author"]["display_name"]
        for a in item.get("authorships", [])
        if a.get("author", {}).get("display_name")
    ]
    doi_raw = item.get("doi") or ""
    doi = doi_raw.replace("https://doi.org/", "").strip() or None

    oa = item.get("open_access", {}) or {}

    return {
        "title": item.get("title") or "",
        "authors": authors,
        "year": item.get("publication_year"),
        "doi": doi,
        "url": item.get("id"),
        "abstract": reconstruct_abstract(item.get("abstract_inverted_index")),
        "claims": [],
        "methods": [],
        "limitations": [],
        "cited_by_count": item.get("cited_by_count"),
        "open_access_url": oa.get("oa_url"),
        "openalex_id": item.get("id"),
        "decision": "maybe",
        "notes": "",
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Search OpenAlex for thesis evidence.")
    parser.add_argument("query", help="Research question or search terms")
    parser.add_argument("--year-from", type=int, default=2000)
    parser.add_argument("--per-page", type=int, default=20)
    parser.add_argument("--sort", choices=["cited_by_count", "publication_date"], default="cited_by_count")
    parser.add_argument("--open-access", action="store_true")
    parser.add_argument("--email", default=None, help="Polite pool email (recommended)")
    args = parser.parse_args()

    url = build_url(
        query=args.query,
        year_from=args.year_from,
        per_page=args.per_page,
        sort=args.sort,
        open_access=args.open_access,
        email=args.email,
    )

    try:
        data = fetch_json(url)
    except Exception as exc:
        raise SystemExit(f"OpenAlex API error: {exc}") from exc

    results = data.get("results", [])
    meta = data.get("meta", {})

    output = {
        "query": args.query,
        "platform": "OpenAlex",
        "api_url": url,
        "searched_at": None,
        "total_results": meta.get("count"),
        "summary": None,
        "papers": [normalize_paper(item) for item in results],
        "gaps": [],
    }

    print(json.dumps(output, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
