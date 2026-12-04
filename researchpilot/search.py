"""Federated academic search and metadata-preserving deduplication."""
from __future__ import annotations

import copy
from typing import Any

from researchpilot.common import paper_key, utc_now_iso
from researchpilot.sources.arxiv import search_arxiv

try:
    from researchpilot.sources.openalex import search_openalex
except ImportError:
    search_openalex = None  # type: ignore[assignment]

_SUPPORTED_SOURCES = ("openalex", "arxiv")
_ARXIV_SORTS = {"relevance", "submittedDate", "lastUpdatedDate"}


def _is_missing(value: Any) -> bool:
    return value is None or value == "" or value == [] or value == {}


def _merge_paper(existing: dict[str, Any], candidate: dict[str, Any]) -> None:
    """Merge missing metadata from candidate into existing paper dict."""
    if (
        existing.get("title") in (None, "", "Untitled")
        and candidate.get("title") not in (None, "", "Untitled")
    ):
        existing["title"] = candidate["title"]

    existing_cs = existing.get("citation_status")
    candidate_cs = candidate.get("citation_status")
    if (
        isinstance(existing_cs, dict)
        and not existing_cs.get("counts_available")
        and isinstance(candidate_cs, dict)
        and candidate_cs.get("counts_available")
    ):
        existing["citation_status"] = copy.deepcopy(candidate_cs)

    for key, val in candidate.items():
        if _is_missing(val):
            continue
        if key not in existing or _is_missing(existing.get(key)):
            existing[key] = copy.deepcopy(val)


def dedupe_papers(papers: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Deduplicate papers by canonical paper_key while merging missing metadata."""
    seen_index: dict[str, int] = {}
    out: list[dict[str, Any]] = []

    for paper in papers:
        item = copy.deepcopy(paper)
        key = paper_key(item)
        if not key:
            out.append(item)
            continue
        if key in seen_index:
            _merge_paper(out[seen_index[key]], item)
            continue
        seen_index[key] = len(out)
        out.append(item)

    return out


def _map_arxiv_sort(sort: str) -> str:
    if sort == "publication_date":
        return "submittedDate"
    if sort in _ARXIV_SORTS:
        return sort
    return "relevance"


def federated_search(
    query: str,
    sources: list[str] | None = None,
    year_from: int = 2000,
    per_page: int = 10,
    sort: str = "cited_by_count",
    open_access: bool = False,
    email: str | None = None,
    use_cache: bool = True,
) -> dict[str, Any]:
    """Search across supported academic sources and return a deduplicated evidence card."""
    if sources is None:
        req_sources = list(_SUPPORTED_SOURCES)
    else:
        req_sources = list(
            dict.fromkeys(s.strip().lower() for s in sources if s and s.strip())
        )

    used_sources: list[str] = []
    raw_papers: list[dict[str, Any]] = []
    gaps: list[str] = []

    for src in req_sources:
        try:
            if src == "openalex":
                oa_fn = search_openalex
                if oa_fn is None:
                    from researchpilot.sources.openalex import (
                        search_openalex as oa_fn,
                    )
                res = oa_fn(
                    query=query,
                    year_from=year_from,
                    per_page=per_page,
                    sort=sort,
                    open_access=open_access,
                    email=email,
                    use_cache=use_cache,
                )
            elif src == "arxiv":
                res = search_arxiv(
                    query=query,
                    year_from=year_from,
                    max_results=per_page,
                    sort_by=_map_arxiv_sort(sort),
                    use_cache=use_cache,
                )
            else:
                gaps.append(f"Unsupported source: {src}")
                continue
        except Exception as exc:
            gaps.append(f"{src} search failed: {exc}")
            continue

        used_sources.append(src)
        raw_papers.extend(res.get("papers", []))
        gaps.extend(res.get("gaps", []))

    merged = dedupe_papers(raw_papers)
    return {
        "query": query,
        "platform": "+".join(used_sources) or "ResearchPilot",
        "sources_requested": req_sources,
        "sources_succeeded": used_sources,
        "searched_at": utc_now_iso(),
        "total_results": len(merged),
        "summary": None,
        "papers": merged,
        "gaps": gaps,
    }
