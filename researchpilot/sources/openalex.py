"""OpenAlex search and citation-graph expansion connector (stdlib only)."""
from __future__ import annotations

import sys
import urllib.parse
from typing import Any, Callable

from researchpilot.common import clean_doi, default_email, fetch_json, paper_key, utc_now_iso

BASE_URL = "https://api.openalex.org/works"
SELECT_FIELDS = "id,doi,title,authorships,publication_year,cited_by_count,concepts"
SEARCH_SELECT_FIELDS = ",".join([
    "id",
    "doi",
    "title",
    "authorships",
    "publication_year",
    "abstract_inverted_index",
    "cited_by_count",
    "concepts",
    "open_access",
])


def reconstruct_abstract(inverted_index: dict[str, list[int]] | None) -> str | None:
    """Reconstruct plain-text abstract from an OpenAlex abstract_inverted_index."""
    if not inverted_index:
        return None
    positions: dict[int, str] = {}
    for word, pos_list in inverted_index.items():
        for pos in pos_list:
            positions[pos] = word
    if not positions:
        return None
    return " ".join(positions[i] for i in sorted(positions))


def build_search_url(
    query: str,
    year_from: int = 2000,
    per_page: int = 20,
    sort: str = "cited_by_count",
    open_access: bool = False,
    email: str | None = None,
) -> str:
    """Build an OpenAlex works search URL with filters and field projection."""
    clamped_per_page = max(1, min(per_page, 200))
    filters = [f"publication_year:>{year_from - 1}", "type:article"]
    if open_access:
        filters.append("is_oa:true")

    params: dict[str, str] = {
        "search": query,
        "filter": ",".join(filters),
        "sort": f"{sort}:desc",
        "per-page": str(clamped_per_page),
        "select": SEARCH_SELECT_FIELDS,
    }
    if email:
        params["mailto"] = email

    return BASE_URL + "?" + urllib.parse.urlencode(params)


def normalize_paper(item: dict[str, Any]) -> dict[str, Any]:
    """Normalize an OpenAlex work record into a ResearchPilot paper evidence card."""
    authors = [
        a["author"]["display_name"]
        for a in (item.get("authorships") or [])
        if (a.get("author") or {}).get("display_name")
    ]
    doi = clean_doi(item.get("doi"))
    oa = item.get("open_access") or {}
    cited_by = item.get("cited_by_count")

    return {
        "title": item.get("title") or "Untitled",
        "authors": authors,
        "year": item.get("publication_year"),
        "doi": doi,
        "url": item.get("id"),
        "abstract": reconstruct_abstract(item.get("abstract_inverted_index")),
        "claims": [],
        "methods": [],
        "limitations": [],
        "citation_status": {
            "counts_available": cited_by is not None,
            "supporting": None,
            "contrasting": None,
            "mentioning": cited_by,
        },
        "cited_by_count": cited_by,
        "open_access_url": oa.get("oa_url"),
        "openalex_id": item.get("id"),
        "source": "OpenAlex",
        "decision": "maybe",
        "notes": "",
    }


def search_openalex(
    query: str,
    year_from: int = 2000,
    per_page: int = 20,
    sort: str = "cited_by_count",
    open_access: bool = False,
    email: str | None = None,
    use_cache: bool = True,
    fetcher: Callable[..., dict[str, Any]] | None = None,
) -> dict[str, Any]:
    """Query OpenAlex works search and return schema-compliant output dict."""
    resolved_email = default_email(email)
    url = build_search_url(
        query=query,
        year_from=year_from,
        per_page=per_page,
        sort=sort,
        open_access=open_access,
        email=resolved_email,
    )
    fetch = fetcher or fetch_json
    data = fetch(url, use_cache=use_cache)
    results = data.get("results", [])
    meta = data.get("meta", {})

    return {
        "query": query,
        "platform": "OpenAlex",
        "api_url": url,
        "searched_at": utc_now_iso(),
        "total_results": meta.get("count"),
        "summary": None,
        "papers": [normalize_paper(item) for item in results],
        "gaps": [],
    }


def resolve_seed(
    doi: str,
    email: str | None = None,
    use_cache: bool = True,
    fetcher: Callable[..., dict[str, Any]] | None = None,
) -> dict[str, Any] | None:
    """Resolve a seed DOI to its OpenAlex work record (id, title, referenced_works)."""
    doi_clean = clean_doi(doi)
    if not doi_clean:
        return None
    url = f"{BASE_URL}/https://doi.org/{urllib.parse.quote(doi_clean, safe='')}"
    params: dict[str, str] = {"select": "id,title,referenced_works"}
    if email:
        params["mailto"] = email
    url += "?" + urllib.parse.urlencode(params)
    fetch = fetcher or fetch_json
    try:
        return fetch(url, use_cache=use_cache)
    except Exception as exc:
        print(f"Warning: could not resolve seed DOI {doi_clean}: {exc}", file=sys.stderr)
        return None


def fetch_related(
    openalex_id: str,
    direction: str = "both",
    per_page: int = 20,
    year_from: int | None = None,
    email: str | None = None,
    referenced_works: list[str] | None = None,
    use_cache: bool = True,
    fetcher: Callable[..., dict[str, Any]] | None = None,
) -> list[dict[str, Any]]:
    """Fetch forward (citing) and/or backward (referenced) OpenAlex works for a seed."""
    results: list[dict[str, Any]] = []
    short_id = openalex_id.split("/")[-1]
    clamped_per_page = max(1, min(per_page, 50))
    fetch = fetcher or fetch_json

    if direction in ("forward", "both"):
        filter_parts = [f"cites:{short_id}"]
        if year_from is not None:
            filter_parts.append(f"publication_year:>{year_from - 1}")
        params: dict[str, str] = {
            "filter": ",".join(filter_parts),
            "sort": "cited_by_count:desc",
            "per-page": str(clamped_per_page),
            "select": SELECT_FIELDS,
        }
        if email:
            params["mailto"] = email
        url = BASE_URL + "?" + urllib.parse.urlencode(params)
        try:
            data = fetch(url, use_cache=use_cache)
            results.extend(data.get("results", []))
        except Exception as exc:
            print(f"Warning: forward expansion failed for {short_id}: {exc}", file=sys.stderr)

    if direction in ("backward", "both") and referenced_works:
        ref_ids = [r.split("/")[-1] for r in referenced_works[:clamped_per_page] if r]
        if ref_ids:
            filter_parts = [f"openalex:{'|'.join(ref_ids)}"]
            if year_from is not None:
                filter_parts.append(f"publication_year:>{year_from - 1}")
            params = {
                "filter": ",".join(filter_parts),
                "sort": "cited_by_count:desc",
                "per-page": str(len(ref_ids)),
                "select": SELECT_FIELDS,
            }
            if email:
                params["mailto"] = email
            url = BASE_URL + "?" + urllib.parse.urlencode(params)
            try:
                data = fetch(url, use_cache=use_cache)
                results.extend(data.get("results", []))
            except Exception as exc:
                print(f"Warning: backward expansion failed for {short_id}: {exc}", file=sys.stderr)

    return results


def normalize_related(item: dict[str, Any]) -> dict[str, Any]:
    """Normalize an OpenAlex related work into the openalex-expand paper schema."""
    authors = [
        a["author"]["display_name"]
        for a in (item.get("authorships") or [])
        if (a.get("author") or {}).get("display_name")
    ]
    doi = clean_doi(item.get("doi"))
    return {
        "title": item.get("title") or "Untitled",
        "authors": authors,
        "year": item.get("publication_year"),
        "doi": doi,
        "url": item.get("id"),
        "cited_by_count": item.get("cited_by_count"),
        "relationship": "background",
        "decision": "maybe",
        "notes": "",
    }


def dedupe_related(papers: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Deduplicate normalized related papers preserving first-seen order."""
    seen: set[str] = set()
    out: list[dict[str, Any]] = []
    for paper in papers:
        key = paper_key(paper)
        if key and key not in seen:
            seen.add(key)
            out.append(paper)
    return out


def extract_authors(papers: list[dict[str, Any]]) -> list[str]:
    """Return authors appearing in at least two related papers, sorted by frequency."""
    counts: dict[str, int] = {}
    for paper in papers:
        for author in paper.get("authors", []):
            counts[author] = counts.get(author, 0) + 1
    return [a for a, count in sorted(counts.items(), key=lambda x: -x[1]) if count >= 2]


def extract_concept_clusters(raw_items: list[dict[str, Any]], limit: int = 8) -> list[str]:
    """Return top OpenAlex concept names appearing in at least two items."""
    counts: dict[str, int] = {}
    for item in raw_items:
        for concept in (item.get("concepts") or [])[:5]:
            name = concept.get("display_name")
            if name:
                counts[name] = counts.get(name, 0) + 1
    return [name for name, count in sorted(counts.items(), key=lambda x: -x[1]) if count >= 2][:limit]


def expand_dois(
    dois: list[str],
    direction: str = "both",
    per_page: int = 20,
    year_from: int | None = None,
    email: str | None = None,
    use_cache: bool = True,
    fetcher: Callable[..., dict[str, Any]] | None = None,
) -> dict[str, Any]:
    """Expand one or more seed DOIs via the OpenAlex citation graph."""
    resolved_email = default_email(email)
    seed_papers: list[dict[str, Any]] = []
    all_related: list[dict[str, Any]] = []

    for raw_doi in dois:
        doi_clean = clean_doi(raw_doi)
        if not doi_clean:
            continue
        seed_work = resolve_seed(doi_clean, email=resolved_email, use_cache=use_cache, fetcher=fetcher)
        oa_id = seed_work.get("id") if seed_work else None
        seed_title = (seed_work.get("title") if seed_work else None) or doi_clean
        seed_papers.append({"title": seed_title, "doi": doi_clean, "openalex_id": oa_id})
        if oa_id:
            refs = seed_work.get("referenced_works", []) if seed_work else []
            related = fetch_related(
                oa_id,
                direction=direction,
                per_page=per_page,
                year_from=year_from,
                email=resolved_email,
                referenced_works=refs,
                use_cache=use_cache,
                fetcher=fetcher,
            )
            all_related.extend(related)

    related_normalized = dedupe_related([normalize_related(r) for r in all_related])
    authors_to_watch = extract_authors(related_normalized)
    concept_clusters = extract_concept_clusters(all_related)
    next_searches = [f"{c}" for c in concept_clusters[:3]]

    return {
        "platform": "OpenAlex",
        "seed_papers": seed_papers,
        "related_papers": related_normalized,
        "authors_to_watch": authors_to_watch,
        "concept_clusters": concept_clusters,
        "next_searches": next_searches,
    }
