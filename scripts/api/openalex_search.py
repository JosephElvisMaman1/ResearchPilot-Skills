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
from pathlib import Path
from typing import Any

_ROOT = Path(__file__).resolve().parents[2]
if str(_ROOT) not in sys.path:
    sys.path.insert(0, str(_ROOT))

from researchpilot.common import fetch_json as _default_fetch_json
from researchpilot.sources import openalex as _openalex

# Force UTF-8 output on Windows
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

BASE_URL = _openalex.BASE_URL
fetch_json = _default_fetch_json
reconstruct_abstract = _openalex.reconstruct_abstract
normalize_paper = _openalex.normalize_paper


def build_url(
    query: str,
    year_from: int,
    per_page: int,
    sort: str,
    open_access: bool,
    email: str | None,
) -> str:
    return _openalex.build_search_url(
        query=query,
        year_from=year_from,
        per_page=per_page,
        sort=sort,
        open_access=open_access,
        email=email,
    )


def main() -> None:
    parser = argparse.ArgumentParser(description="Search OpenAlex for thesis evidence.")
    parser.add_argument("query", help="Research question or search terms")
    parser.add_argument("--year-from", type=int, default=2000)
    parser.add_argument("--per-page", type=int, default=20)
    parser.add_argument("--sort", choices=["cited_by_count", "publication_date"], default="cited_by_count")
    parser.add_argument("--open-access", action="store_true")
    parser.add_argument("--email", default=None, help="Polite pool email (or set RESEARCHPILOT_EMAIL)")
    parser.add_argument("--no-cache", action="store_true", help="Bypass local disk cache")
    args = parser.parse_args()

    fetcher = fetch_json if fetch_json is not _default_fetch_json else None
    try:
        output = _openalex.search_openalex(
            query=args.query,
            year_from=args.year_from,
            per_page=args.per_page,
            sort=args.sort,
            open_access=args.open_access,
            email=args.email,
            use_cache=not args.no_cache,
            fetcher=fetcher,
        )
    except Exception as exc:
        raise SystemExit(f"OpenAlex API error: {exc}") from exc

    print(json.dumps(output, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()

