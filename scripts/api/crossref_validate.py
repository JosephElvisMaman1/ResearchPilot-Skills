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
from pathlib import Path
from typing import Any

_ROOT = Path(__file__).resolve().parents[2]
if str(_ROOT) not in sys.path:
    sys.path.insert(0, str(_ROOT))

from researchpilot.common import default_email, fetch_json as _default_fetch_json
from researchpilot.sources import crossref as _crossref

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

CROSSREF_BASE = _crossref.CROSSREF_BASE
S2_BASE = _crossref.S2_BASE
fetch_json = _default_fetch_json
assign_risk = _crossref.assign_risk


def validate_doi(
    raw_doi: str,
    email: str | None = None,
    semantic: bool = False,
    use_cache: bool = True,
) -> dict[str, Any]:
    fetcher = fetch_json if fetch_json is not _default_fetch_json else None
    return _crossref.validate_doi(
        raw_doi,
        email=email,
        semantic=semantic,
        use_cache=use_cache,
        fetcher=fetcher,
    )


def enrich_papers_json(
    data: dict[str, Any],
    email: str | None = None,
    semantic: bool = False,
    use_cache: bool = True,
) -> dict[str, Any]:
    fetcher = fetch_json if fetch_json is not _default_fetch_json else None
    return _crossref.enrich_papers_json(
        data,
        email=email,
        semantic=semantic,
        use_cache=use_cache,
        fetcher=fetcher,
    )


def main() -> None:
    parser = argparse.ArgumentParser(description="Validate paper(s) via CrossRef.")
    parser.add_argument("doi", nargs="?", help="DOI (e.g. 10.1016/j.ijheh.2020.113629)")
    parser.add_argument("--from-json", dest="from_json", default=None, help="Enrich papers in an evidence-card JSON file (or '-' for stdin)")
    parser.add_argument("--email", default=None, help="Polite pool email (or set RESEARCHPILOT_EMAIL)")
    parser.add_argument("--semantic", action="store_true", help="Also query Semantic Scholar")
    parser.add_argument("--no-cache", action="store_true", help="Bypass local disk cache")
    args = parser.parse_args()

    email = default_email(args.email)
    use_cache = not args.no_cache

    if args.from_json:
        raw = sys.stdin.read() if args.from_json == "-" else Path(args.from_json).read_text(encoding="utf-8")
        data = json.loads(raw)
        enriched = enrich_papers_json(data, email=email, semantic=args.semantic, use_cache=use_cache)
        print(json.dumps(enriched, ensure_ascii=False, indent=2))
        return

    if not args.doi:
        parser.error("Provide a DOI or --from-json <path | ->")

    try:
        output = validate_doi(args.doi, email=email, semantic=args.semantic, use_cache=use_cache)
    except ValueError as exc:
        raise SystemExit(str(exc)) from exc
    except Exception as exc:
        raise SystemExit(f"CrossRef API error: {exc}") from exc

    print(json.dumps(output, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()

