"""Expand seed papers into related work via OpenAlex citation graph.

Usage:
    python scripts/api/openalex_expand.py DOI [DOI ...] [OPTIONS]

Options:
    --direction DIRECTION   forward, backward, or both (default: both)
    --per-page INT          Results per seed per direction (default: 20)
    --year-from INT         Minimum publication year filter
    --email EMAIL           Polite pool email (recommended)

Output:
    JSON matching schemas/openalex-expand.schema.json printed to stdout.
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


BASE_URL = "https://api.openalex.org/works"
SELECT_FIELDS = "id,doi,title,authorships,publication_year,cited_by_count,concepts"


def fetch_json(url: str) -> dict[str, Any]:
    req = urllib.request.Request(url, headers={"User-Agent": "thesis-research-skills/1.0"})
    with urllib.request.urlopen(req, timeout=15) as resp:
        return json.loads(resp.read().decode("utf-8"))


def resolve_openalex_id(doi: str, email: str | None) -> str | None:
    doi_clean = doi.strip().lstrip("https://doi.org/")
    url = f"{BASE_URL}/https://doi.org/{urllib.parse.quote(doi_clean, safe='')}"
    if email:
        url += f"?mailto={urllib.parse.quote(email)}"
    try:
        data = fetch_json(url)
        return data.get("id")
    except Exception:
        return None


def fetch_related(openalex_id: str, direction: str, per_page: int,
                  year_from: int | None, email: str | None) -> list[dict[str, Any]]:
    results = []
    short_id = openalex_id.split("/")[-1]

    if direction in ("forward", "both"):
        params: dict[str, str] = {
            "filter": f"cites:{short_id}" + (f",publication_year:>{year_from}" if year_from else ""),
            "sort": "cited_by_count:desc",
            "per-page": str(per_page),
            "select": SELECT_FIELDS,
        }
        if email:
            params["mailto"] = email
        url = BASE_URL + "?" + urllib.parse.urlencode(params)
        try:
            data = fetch_json(url)
            results.extend(data.get("results", []))
        except Exception:
            pass

    if direction in ("backward", "both"):
        url = f"{BASE_URL}/{short_id}/references?select={SELECT_FIELDS}&per-page={per_page}"
        if email:
            url += f"&mailto={urllib.parse.quote(email)}"
        try:
            data = fetch_json(url)
            results.extend(data.get("results", []))
        except Exception:
            pass

    return results


def normalize_related(item: dict[str, Any]) -> dict[str, Any]:
    authors = [
        a["author"]["display_name"]
        for a in item.get("authorships", [])
        if a.get("author", {}).get("display_name")
    ]
    doi_raw = item.get("doi") or ""
    doi = doi_raw.replace("https://doi.org/", "").strip() or None
    return {
        "title": item.get("title") or "",
        "authors": authors,
        "year": item.get("publication_year"),
        "doi": doi,
        "url": item.get("id"),
        "cited_by_count": item.get("cited_by_count"),
        "relationship": "background",
        "decision": "maybe",
        "notes": "",
    }


def dedupe(papers: list[dict[str, Any]]) -> list[dict[str, Any]]:
    seen: set[str] = set()
    out = []
    for p in papers:
        key = (p.get("doi") or p.get("url") or p.get("title") or "").lower().strip()
        if key and key not in seen:
            seen.add(key)
            out.append(p)
    return out


def extract_authors(papers: list[dict[str, Any]]) -> list[str]:
    counts: dict[str, int] = {}
    for p in papers:
        for a in p.get("authors", []):
            counts[a] = counts.get(a, 0) + 1
    return [a for a, _ in sorted(counts.items(), key=lambda x: -x[1]) if counts[a] >= 2]


def main() -> None:
    parser = argparse.ArgumentParser(description="Expand seed papers via OpenAlex citation graph.")
    parser.add_argument("dois", nargs="+", help="One or more DOIs to expand from")
    parser.add_argument("--direction", choices=["forward", "backward", "both"], default="both")
    parser.add_argument("--per-page", type=int, default=20)
    parser.add_argument("--year-from", type=int, default=None)
    parser.add_argument("--email", default=None)
    args = parser.parse_args()

    if len(args.dois) > 3:
        print("Warning: expanding more than 3 seeds at once may return very large result sets.",
              file=__import__("sys").stderr)

    seed_papers = []
    all_related: list[dict[str, Any]] = []

    for doi in args.dois:
        oa_id = resolve_openalex_id(doi, args.email)
        seed_papers.append({"title": doi, "doi": doi.lstrip("https://doi.org/"), "openalex_id": oa_id})
        if oa_id:
            related = fetch_related(oa_id, args.direction, args.per_page, args.year_from, args.email)
            all_related.extend(related)

    related_normalized = dedupe([normalize_related(r) for r in all_related])
    authors_to_watch = extract_authors(related_normalized)

    output = {
        "platform": "OpenAlex",
        "seed_papers": seed_papers,
        "related_papers": related_normalized,
        "authors_to_watch": authors_to_watch,
        "concept_clusters": [],
        "next_searches": [],
    }

    print(json.dumps(output, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
