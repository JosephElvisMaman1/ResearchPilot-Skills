from __future__ import annotations

import json
import sys
from pathlib import Path


def main() -> None:
    if len(sys.argv) != 2:
        raise SystemExit("Usage: python scripts/export_markdown.py <evidence-card.json | ->")

    raw = sys.stdin.read() if sys.argv[1] == "-" else Path(sys.argv[1]).read_text(encoding="utf-8")
    data = json.loads(raw)
    print(f"# Evidence Notes\n\nQuery: {data.get('query', '')}\n")
    if data.get("summary"):
        print(f"Summary: {data['summary']}\n")

    for paper in data.get("papers", []):
        print(f"## {paper.get('title', 'Untitled')}")
        print(f"- Decision: {paper.get('decision', 'maybe')}")
        print(f"- Year: {paper.get('year') or 'unknown'}")
        print(f"- DOI: {paper.get('doi') or 'none'}")
        for claim in paper.get("claims", []):
            print(f"- Claim: {claim}")
        for limit in paper.get("limitations", []):
            print(f"- Limitation: {limit}")
        print()


if __name__ == "__main__":
    main()

