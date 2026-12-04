from __future__ import annotations

import json
import re
import sys
from pathlib import Path

_DOI_PREFIX_RE = re.compile(r"^(?:https?://(?:dx\.)?doi\.org/|doi:)", re.IGNORECASE)


def _norm_key(paper: dict) -> str:
    raw_doi = (paper.get("doi") or "").strip()
    if raw_doi:
        return _DOI_PREFIX_RE.sub("", raw_doi).strip().lower()
    return (paper.get("title") or "").strip().lower()


def dedupe_papers(papers: list[dict]) -> list[dict]:
    seen: set[str] = set()
    out: list[dict] = []
    for paper in papers:
        key = _norm_key(paper)
        if not key or key in seen:
            continue
        seen.add(key)
        out.append(paper)
    return out


def main() -> None:
    if len(sys.argv) != 2:
        raise SystemExit("Usage: python scripts/dedupe_by_doi.py <evidence-card.json | ->")

    raw = sys.stdin.read() if sys.argv[1] == "-" else Path(sys.argv[1]).read_text(encoding="utf-8")
    data = json.loads(raw)
    data["papers"] = dedupe_papers(data.get("papers", []))
    print(json.dumps(data, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()

