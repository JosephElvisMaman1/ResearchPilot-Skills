from __future__ import annotations

import json
import re
import sys
from pathlib import Path


def cite_key(paper: dict) -> str:
    author = (paper.get("authors") or ["source"])[0].split()[-1].lower()
    year = str(paper.get("year") or "nd")
    title_word = re.sub(r"[^a-z0-9]+", "", (paper.get("title") or "paper").split()[0].lower())
    return f"{author}{year}{title_word}"


def main() -> None:
    if len(sys.argv) != 2:
        raise SystemExit("Usage: python scripts/export_bibtex.py <evidence-card.json>")

    data = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    for paper in data.get("papers", []):
        authors = " and ".join(paper.get("authors") or [])
        print(f"@article{{{cite_key(paper)},")
        print(f"  title = {{{paper.get('title', '')}}},")
        if authors:
            print(f"  author = {{{authors}}},")
        if paper.get("year"):
            print(f"  year = {{{paper['year']}}},")
        if paper.get("doi"):
            print(f"  doi = {{{paper['doi']}}},")
        if paper.get("url"):
            print(f"  url = {{{paper['url']}}},")
        print("}\n")


if __name__ == "__main__":
    main()

