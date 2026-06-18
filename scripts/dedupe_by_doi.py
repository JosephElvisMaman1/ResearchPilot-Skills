from __future__ import annotations

import json
import sys
from pathlib import Path


def main() -> None:
    if len(sys.argv) != 2:
        raise SystemExit("Usage: python scripts/dedupe_by_doi.py <evidence-card.json>")

    data = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    seen: set[str] = set()
    papers = []

    for paper in data.get("papers", []):
        key = (paper.get("doi") or paper.get("title") or "").strip().lower()
        if not key or key in seen:
            continue
        seen.add(key)
        papers.append(paper)

    data["papers"] = papers
    print(json.dumps(data, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()

