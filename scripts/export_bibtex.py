from __future__ import annotations

import json
import re
import sys
from pathlib import Path


def _clean_token(text: str, fallback: str) -> str:
    cleaned = re.sub(r"[^a-z0-9]+", "", text.lower())
    return cleaned or fallback


def cite_key(paper: dict) -> str:
    authors = paper.get("authors") or []
    first_author = authors[0].strip() if authors and authors[0].strip() else "source"
    author_token = _clean_token(first_author.split()[-1], "source")
    year = str(paper.get("year") or "nd")
    title_words = (paper.get("title") or "").split()
    title_token = _clean_token(title_words[0], "paper") if title_words else "paper"
    return f"{author_token}{year}{title_token}"


def escape_bibtex(text: str) -> str:
    for ch in ("&", "%", "#", "_"):
        text = text.replace(ch, f"\\{ch}")
    return text


def format_bibtex(papers: list[dict]) -> str:
    used_keys: dict[str, int] = {}
    entries: list[str] = []
    for paper in papers:
        base_key = cite_key(paper)
        count = used_keys.get(base_key, 0)
        used_keys[base_key] = count + 1
        key = base_key if count == 0 else f"{base_key}_{count + 1}"

        lines = [f"@article{{{key},"]
        lines.append(f"  title = {{{escape_bibtex(paper.get('title') or '')}}},")
        authors = " and ".join(escape_bibtex(a) for a in (paper.get("authors") or []))
        if authors:
            lines.append(f"  author = {{{authors}}},")
        if paper.get("year"):
            lines.append(f"  year = {{{paper['year']}}},")
        if paper.get("doi"):
            lines.append(f"  doi = {{{paper['doi']}}},")
        if paper.get("url"):
            lines.append(f"  url = {{{paper['url']}}},")
        lines.append("}")
        entries.append("\n".join(lines))
    return "\n\n".join(entries) + ("\n" if entries else "")


def main() -> None:
    if len(sys.argv) != 2:
        raise SystemExit("Usage: python scripts/export_bibtex.py <evidence-card.json | ->")

    raw = sys.stdin.read() if sys.argv[1] == "-" else Path(sys.argv[1]).read_text(encoding="utf-8")
    data = json.loads(raw)
    sys.stdout.write(format_bibtex(data.get("papers", [])))


if __name__ == "__main__":
    main()

