"""Bibliography and synthesis exporters supporting evidence cards and thesis memory."""
from __future__ import annotations

import re
from typing import Any

from researchpilot.common import paper_key

_MEMORY_BUCKETS = ("accepted_papers", "maybe_papers", "rejected_papers")


def _is_memory_data(data: dict[str, Any]) -> bool:
    return any(bucket in data for bucket in _MEMORY_BUCKETS)


def collect_papers(data: dict[str, Any], only_accepted: bool = False) -> list[dict[str, Any]]:
    """Collect papers from either an evidence-card dict or a thesis-memory dict."""
    if _is_memory_data(data):
        if only_accepted:
            return list(data.get("accepted_papers") or [])
        combined: list[dict[str, Any]] = []
        for bucket in _MEMORY_BUCKETS:
            combined.extend(data.get(bucket) or [])
        return combined

    papers = list(data.get("papers") or [])
    if only_accepted:
        return [p for p in papers if p.get("decision") == "keep"]
    return papers


def _clean_token(text: str, fallback: str) -> str:
    cleaned = re.sub(r"[^a-z0-9]+", "", text.lower())
    return cleaned or fallback


def cite_key(paper: dict[str, Any]) -> str:
    """Generate a BibTeX citation key consistent with scripts/export_bibtex.py."""
    authors = paper.get("authors") or []
    first_author = (
        authors[0].strip()
        if authors and isinstance(authors[0], str) and authors[0].strip()
        else "source"
    )
    author_token = _clean_token(first_author.split()[-1], "source")
    year = str(paper.get("year") or "nd")
    title_words = (paper.get("title") or "").split()
    title_token = _clean_token(title_words[0], "paper") if title_words else "paper"
    return f"{author_token}{year}{title_token}"


def escape_bibtex(text: str) -> str:
    """Escape special BibTeX characters."""
    for ch in ("&", "%", "#", "_"):
        text = text.replace(ch, f"\\{ch}")
    return text


def export_bibtex(data: dict[str, Any], only_accepted: bool = False) -> str:
    """Export papers to BibTeX format."""
    papers = collect_papers(data, only_accepted=only_accepted)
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


def export_markdown(data: dict[str, Any], only_accepted: bool = False) -> str:
    """Export papers to Markdown evidence notes."""
    papers = collect_papers(data, only_accepted=only_accepted)
    lines: list[str] = ["# Evidence Notes", ""]
    if _is_memory_data(data) and not data.get("query"):
        lines.append(f"Topic: {data.get('topic', '')}")
    else:
        lines.append(f"Query: {data.get('query', '')}")
    lines.append("")

    if data.get("summary"):
        lines.append(f"Summary: {data['summary']}")
        lines.append("")

    for paper in papers:
        lines.append(f"## {paper.get('title', 'Untitled')}")
        lines.append(f"- Decision: {paper.get('decision', 'maybe')}")
        lines.append(f"- Year: {paper.get('year') or 'unknown'}")
        lines.append(f"- DOI: {paper.get('doi') or 'none'}")
        for claim in paper.get("claims") or []:
            lines.append(f"- Claim: {claim}")
        for limit in paper.get("limitations") or []:
            lines.append(f"- Limitation: {limit}")
        lines.append("")

    return "\n".join(lines).rstrip() + "\n"


def export_ris(data: dict[str, Any], only_accepted: bool = False) -> str:
    """Export papers to standard RIS format."""
    papers = collect_papers(data, only_accepted=only_accepted)
    records: list[str] = []
    for paper in papers:
        lines = ["TY  - JOUR"]
        title = re.sub(r"\s+", " ", (paper.get("title") or "Untitled")).strip()
        lines.append(f"TI  - {title}")
        for author in paper.get("authors") or []:
            cleaned_author = re.sub(r"\s+", " ", str(author)).strip()
            if cleaned_author:
                lines.append(f"AU  - {cleaned_author}")
        if paper.get("year"):
            lines.append(f"PY  - {paper['year']}")
        if paper.get("doi"):
            lines.append(f"DO  - {paper['doi']}")
        if paper.get("url"):
            lines.append(f"UR  - {paper['url']}")
        if paper.get("abstract"):
            abstract = re.sub(r"\s+", " ", str(paper["abstract"])).strip()
            if abstract:
                lines.append(f"AB  - {abstract}")
        lines.append("ER  - ")
        records.append("\n".join(lines))
    return "\n\n".join(records) + ("\n" if records else "")


def _format_author_year(paper: dict[str, Any]) -> str:
    authors = [a.strip() for a in (paper.get("authors") or []) if isinstance(a, str) and a.strip()]
    if not authors:
        author_label = "Unknown"
    else:
        first = authors[0]
        surname = first.split(",", 1)[0].strip() if "," in first else first.split()[-1]
        author_label = f"{surname} et al." if len(authors) > 1 else surname
    year = paper.get("year")
    year_label = str(year) if year else "n.d."
    return f"{author_label} ({year_label})"


def _md_cell(value: str) -> str:
    cleaned = re.sub(r"\s+", " ", value).strip()
    return cleaned.replace("|", "\\|")


def _screening_counts(data: dict[str, Any]) -> dict[str, int]:
    if _is_memory_data(data):
        accepted_list = data.get("accepted_papers") or []
        maybe_list = data.get("maybe_papers") or []
        rejected_list = data.get("rejected_papers") or []
        seen: set[str] = set()
        unkeyed = 0
        for p in [*accepted_list, *maybe_list, *rejected_list]:
            key = paper_key(p)
            if key:
                seen.add(key)
            else:
                unkeyed += 1
        unique = len(seen) + unkeyed
        stats = data.get("screening_stats") or {}
        identified = int(stats.get("identified") if stats.get("identified") is not None else unique)
        return {
            "identified": identified,
            "unique": unique,
            "accepted": len(accepted_list),
            "maybe": len(maybe_list),
            "rejected": len(rejected_list),
        }

    papers = data.get("papers") or []
    seen = set()
    unkeyed = 0
    for p in papers:
        key = paper_key(p)
        if key:
            seen.add(key)
        else:
            unkeyed += 1
    return {
        "identified": len(papers),
        "unique": len(seen) + unkeyed,
        "accepted": sum(1 for p in papers if p.get("decision") == "keep"),
        "maybe": sum(1 for p in papers if (p.get("decision") or "maybe") == "maybe"),
        "rejected": sum(1 for p in papers if p.get("decision") == "reject"),
    }


def export_evidence_matrix(data: dict[str, Any], only_accepted: bool = False) -> str:
    """Export a Markdown evidence synthesis matrix and PRISMA-lite screening summary."""
    counts = _screening_counts(data)
    papers = collect_papers(data, only_accepted=only_accepted)

    lines = [
        "# Evidence Matrix",
        "",
        "## Screening Summary (PRISMA-Lite)",
        f"- Identified: {counts['identified']}",
        f"- Unique: {counts['unique']}",
        f"- Accepted: {counts['accepted']}",
        f"- Maybe: {counts['maybe']}",
        f"- Rejected: {counts['rejected']}",
        "",
        "| Author (Year) | Title | Methods | Key Claims | Limitations | Decision | DOI |",
        "| --- | --- | --- | --- | --- | --- | --- |",
    ]

    for paper in papers:
        author_year = _md_cell(_format_author_year(paper))
        title = _md_cell(paper.get("title") or "Untitled")
        methods = _md_cell("; ".join(paper.get("methods") or []) or "—")
        claims = _md_cell("; ".join(paper.get("claims") or []) or "—")
        limitations = _md_cell("; ".join(paper.get("limitations") or []) or "—")
        decision = _md_cell(str(paper.get("decision") or "maybe"))
        doi = _md_cell(str(paper.get("doi") or "—"))
        lines.append(
            f"| {author_year} | {title} | {methods} | {claims} | {limitations} | {decision} | {doi} |"
        )

    return "\n".join(lines) + "\n"


def export_papers(data: dict[str, Any], fmt: str = "bibtex", only_accepted: bool = False) -> str:
    """Dispatch paper export to bibtex, markdown, ris, or matrix format."""
    normalized = (fmt or "").strip().lower()
    if normalized == "bibtex":
        return export_bibtex(data, only_accepted=only_accepted)
    if normalized == "markdown":
        return export_markdown(data, only_accepted=only_accepted)
    if normalized == "ris":
        return export_ris(data, only_accepted=only_accepted)
    if normalized == "matrix":
        return export_evidence_matrix(data, only_accepted=only_accepted)
    raise ValueError(f"Unsupported export format: {fmt!r}")
