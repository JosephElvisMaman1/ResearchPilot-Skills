"""arXiv Atom API search connector for ResearchPilot."""
from __future__ import annotations

import re
import urllib.parse
import xml.etree.ElementTree as ET
from typing import Any

from researchpilot.common import clean_doi, fetch_text, utc_now_iso

ARXIV_BASE = "https://export.arxiv.org/api/query"

ATOM_NS = "{http://www.w3.org/2005/Atom}"
ARXIV_NS = "{http://arxiv.org/schemas/atom}"
VALID_SORT_BY = {"relevance", "submittedDate", "lastUpdatedDate"}
_YEAR_RE = re.compile(r"^\s*(\d{4})")


def _collapse_ws(text: str | None) -> str:
    if not text:
        return ""
    return " ".join(text.split())


def _extract_arxiv_id(entry_id: str) -> str | None:
    if not entry_id:
        return None
    if "/abs/" in entry_id:
        extracted = entry_id.split("/abs/", 1)[1].strip("/")
        return extracted or None
    tail = entry_id.rstrip("/").rsplit("/", 1)[-1].strip()
    return tail or None


def build_arxiv_url(
    query: str,
    max_results: int = 10,
    sort_by: str = "relevance",
) -> str:
    """Build an arXiv Atom API query URL."""
    if sort_by not in VALID_SORT_BY:
        raise ValueError(
            f"Invalid sort_by {sort_by!r}; expected one of {sorted(VALID_SORT_BY)}."
        )
    clamped = max(1, min(int(max_results), 100))
    params = {
        "search_query": f"all:{query}",
        "start": "0",
        "max_results": str(clamped),
        "sortBy": sort_by,
        "sortOrder": "descending",
    }
    return f"{ARXIV_BASE}?{urllib.parse.urlencode(params)}"


def parse_arxiv_atom(
    xml_text: str,
    year_from: int | None = None,
) -> list[dict[str, Any]]:
    """Parse an arXiv Atom feed into normalized paper dicts matching paper.schema.json."""
    if not xml_text or not xml_text.strip():
        return []

    root = ET.fromstring(xml_text)
    papers: list[dict[str, Any]] = []

    for entry in root.findall(f"{ATOM_NS}entry"):
        entry_id = (entry.findtext(f"{ATOM_NS}id") or "").strip()
        if entry_id.startswith("http://arxiv.org/api/errors"):
            continue

        published_raw = entry.findtext(f"{ATOM_NS}published") or ""
        year_match = _YEAR_RE.match(published_raw)
        year = int(year_match.group(1)) if year_match else None
        if year_from is not None and year is not None and year < year_from:
            continue

        title = _collapse_ws(entry.findtext(f"{ATOM_NS}title")) or "Untitled"

        authors: list[str] = []
        for author_el in entry.findall(f"{ATOM_NS}author"):
            name = _collapse_ws(author_el.findtext(f"{ATOM_NS}name"))
            if name:
                authors.append(name)

        doi = clean_doi(entry.findtext(f"{ARXIV_NS}doi"))
        abstract = _collapse_ws(entry.findtext(f"{ATOM_NS}summary")) or None

        html_link: str | None = None
        pdf_link: str | None = None
        for link_el in entry.findall(f"{ATOM_NS}link"):
            href = (link_el.attrib.get("href") or "").strip()
            if not href:
                continue
            rel = (link_el.attrib.get("rel") or "").strip()
            link_type = (link_el.attrib.get("type") or "").strip()
            link_title = (link_el.attrib.get("title") or "").strip()
            if (link_title == "pdf" or link_type == "application/pdf") and not pdf_link:
                pdf_link = href
            elif (rel == "alternate" or link_type == "text/html") and not html_link:
                html_link = href

        url = entry_id or html_link or None
        arxiv_id = _extract_arxiv_id(entry_id or html_link or "")
        open_access_url = pdf_link or (
            f"https://arxiv.org/pdf/{arxiv_id}.pdf" if arxiv_id else None
        )

        papers.append(
            {
                "title": title,
                "authors": authors,
                "year": year,
                "doi": doi,
                "url": url,
                "abstract": abstract,
                "claims": [],
                "methods": [],
                "limitations": [],
                "open_access_url": open_access_url,
                "arxiv_id": arxiv_id,
                "source": "arXiv",
                "decision": "maybe",
                "notes": "",
            }
        )

    return papers


def search_arxiv(
    query: str,
    year_from: int | None = None,
    max_results: int = 10,
    sort_by: str = "relevance",
    use_cache: bool = True,
) -> dict[str, Any]:
    """Search arXiv and return an evidence-card-compatible dictionary."""
    url = build_arxiv_url(query=query, max_results=max_results, sort_by=sort_by)
    xml_text = fetch_text(url, use_cache=use_cache, cache_ext="xml")
    papers = parse_arxiv_atom(xml_text, year_from=year_from)
    return {
        "query": query,
        "platform": "arXiv",
        "api_url": url,
        "searched_at": utc_now_iso(),
        "total_results": len(papers),
        "summary": None,
        "papers": papers,
        "gaps": [],
    }
