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
from pathlib import Path
from typing import Any

_ROOT = Path(__file__).resolve().parents[2]
if str(_ROOT) not in sys.path:
    sys.path.insert(0, str(_ROOT))

from researchpilot.common import default_email, fetch_json as _default_fetch_json
from researchpilot.sources import openalex as _openalex

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

BASE_URL = _openalex.BASE_URL
SELECT_FIELDS = _openalex.SELECT_FIELDS
fetch_json = _default_fetch_json
normalize_related = _openalex.normalize_related
dedupe = _openalex.dedupe_related
dedupe_related = _openalex.dedupe_related
extract_authors = _openalex.extract_authors
extract_concept_clusters = _openalex.extract_concept_clusters


def resolve_seed(doi: str, email: str | None = None, use_cache: bool = True) -> dict[str, Any] | None:
    fetcher = fetch_json if fetch_json is not _default_fetch_json else None
    return _openalex.resolve_seed(doi, email=email, use_cache=use_cache, fetcher=fetcher)


def fetch_related(
    openalex_id: str,
    direction: str = "both",
    per_page: int = 20,
    year_from: int | None = None,
    email: str | None = None,
    referenced_works: list[str] | None = None,
    use_cache: bool = True,
) -> list[dict[str, Any]]:
    fetcher = fetch_json if fetch_json is not _default_fetch_json else None
    return _openalex.fetch_related(
        openalex_id,
        direction=direction,
        per_page=per_page,
        year_from=year_from,
        email=email,
        referenced_works=referenced_works,
        use_cache=use_cache,
        fetcher=fetcher,
    )


def main() -> None:
    parser = argparse.ArgumentParser(description="Expand seed papers via OpenAlex citation graph.")
    parser.add_argument("dois", nargs="+", help="One or more DOIs to expand from")
    parser.add_argument("--direction", choices=["forward", "backward", "both"], default="both")
    parser.add_argument("--per-page", type=int, default=20)
    parser.add_argument("--year-from", type=int, default=None)
    parser.add_argument("--email", default=None, help="Polite pool email (or set RESEARCHPILOT_EMAIL)")
    parser.add_argument("--no-cache", action="store_true", help="Bypass local disk cache")
    args = parser.parse_args()

    if len(args.dois) > 3:
        print(
            "Warning: expanding more than 3 seeds at once may return very large result sets.",
            file=sys.stderr,
        )

    fetcher = fetch_json if fetch_json is not _default_fetch_json else None
    output = _openalex.expand_dois(
        args.dois,
        direction=args.direction,
        per_page=args.per_page,
        year_from=args.year_from,
        email=default_email(args.email),
        use_cache=not args.no_cache,
        fetcher=fetcher,
    )

    print(json.dumps(output, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()

