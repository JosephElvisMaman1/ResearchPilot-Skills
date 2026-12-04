"""Draft citation auditor for Markdown, LaTeX, and plain text drafts."""
from __future__ import annotations

import re
from typing import Any

from researchpilot.common import clean_doi, default_email, utc_now_iso

_DOI_RE = re.compile(r"10\.\d{4,9}/[^\s\]\)>},;\"']+", re.IGNORECASE)
_PAREN_GROUP_RE = re.compile(r"\(([^()]*\b(?:1[5-9]\d{2}|20\d{2})\b[^()]*)\)")
_LEADING_PREFIX_RE = re.compile(
    r"^(?:e\.g\.|i\.e\.|see\s+also|see|cf\.|compare|for\s+example)\s*,?\s*",
    re.IGNORECASE,
)
_CITE_SEGMENT_RE = re.compile(
    r"^(?P<author>[A-Za-zÀ-ÖØ-öø-ÿ][A-Za-zÀ-ÖØ-öø-ÿ'’\-.\s&]+?)\s*,?\s*"
    r"(?P<year>(?:1[5-9]\d{2}|20\d{2}))[a-z]?"
    r"(?:\s*[:,]\s*(?:pp?\.\s*)?\d+(?:[-–]\d+)?)?$"
)
_ET_AL_RE = re.compile(r"\s+et\s+al\.?$", re.IGNORECASE)


def extract_dois(text: str) -> list[str]:
    """Extract unique cleaned DOIs from text, preserving order of appearance."""
    seen: set[str] = set()
    results: list[str] = []
    for match in _DOI_RE.finditer(text or ""):
        raw = match.group(0).rstrip(".,;:)]}>'\"")
        cleaned = clean_doi(raw)
        if not cleaned:
            continue
        key = cleaned.lower()
        if key not in seen:
            seen.add(key)
            results.append(cleaned)
    return results


def _normalize_author_label(raw_author: str) -> str:
    author = re.sub(r"\s+", " ", raw_author).strip(" ,;")
    author = _ET_AL_RE.sub("", author).strip(" ,;")
    return author


def extract_author_year_citations(text: str) -> list[dict[str, Any]]:
    """Extract unique parenthetical author-year citations from text."""
    seen: set[tuple[str, int]] = set()
    citations: list[dict[str, Any]] = []

    for group_match in _PAREN_GROUP_RE.finditer(text or ""):
        group_body = group_match.group(1)
        for segment in group_body.split(";"):
            seg = _LEADING_PREFIX_RE.sub("", segment.strip()).strip()
            if not seg or "=" in seg:
                continue
            seg_match = _CITE_SEGMENT_RE.match(seg)
            if not seg_match:
                continue

            raw_author = seg_match.group("author")
            author = _normalize_author_label(raw_author)
            if not author or not any(ch.isupper() for ch in author):
                continue
            # Filter out non-citation parentheticals like "(Section 2, 2020)" or "(Figure 1, 2021)"
            if re.search(r"\d", author):
                continue

            year = int(seg_match.group("year"))
            dedup_key = (author.lower(), year)
            if dedup_key in seen:
                continue
            seen.add(dedup_key)
            citations.append(
                {
                    "raw": seg,
                    "author": author,
                    "year": year,
                }
            )
    return citations


def _surname_tokens(author_str: str) -> set[str]:
    cleaned = author_str.strip()
    if not cleaned:
        return set()
    tokens: set[str] = set()
    if "," in cleaned:
        # Handle "Last, First" format
        first_part = cleaned.split(",", 1)[0].strip()
        if first_part:
            tokens.add(first_part.lower())
    parts = re.split(r"\s+", cleaned)
    if parts:
        tokens.add(parts[-1].strip(".,").lower())
    return {t for t in tokens if len(t) > 1}


def _citation_lead_surnames(cite_author: str) -> list[str]:
    # Split multi-author citations like "Sweller & Chandler" or "Sweller and Chandler"
    parts = re.split(r"\s*(?:&|\band\b)\s*", cite_author, flags=re.IGNORECASE)
    surnames: list[str] = []
    for part in parts:
        part = part.strip(" ,.")
        if not part:
            continue
        words = part.split()
        if words:
            surnames.append(words[-1].strip(".,").lower())
    return surnames


def _iter_memory_buckets(memory: dict[str, Any]) -> list[tuple[str, dict[str, Any]]]:
    entries: list[tuple[str, dict[str, Any]]] = []
    for status, bucket in (
        ("accepted", "accepted_papers"),
        ("maybe", "maybe_papers"),
        ("rejected", "rejected_papers"),
    ):
        for paper in memory.get(bucket) or []:
            entries.append((status, paper))
    return entries


def _match_doi_in_memory(
    doi: str,
    memory_entries: list[tuple[str, dict[str, Any]]],
) -> tuple[str | None, dict[str, Any] | None]:
    target = doi.lower()
    for status, paper in memory_entries:
        p_doi = clean_doi(paper.get("doi"))
        if p_doi and p_doi.lower() == target:
            return status, paper
    return None, None


def _match_citation_in_memory(
    cite: dict[str, Any],
    memory_entries: list[tuple[str, dict[str, Any]]],
) -> tuple[str | None, dict[str, Any] | None]:
    cite_year = cite.get("year")
    surnames = _citation_lead_surnames(cite.get("author", ""))
    if not surnames or cite_year is None:
        return None, None
    lead_surname = surnames[0]

    for status, paper in memory_entries:
        if paper.get("year") != cite_year:
            continue
        paper_authors = paper.get("authors") or []
        all_surnames: set[str] = set()
        for pa in paper_authors:
            if isinstance(pa, str):
                all_surnames.update(_surname_tokens(pa))
        if lead_surname in all_surnames:
            return status, paper
    return None, None


def _extract_citation_count(validation_result: dict[str, Any]) -> int | None:
    crossref_meta = validation_result.get("crossref_metadata") or {}
    influential = crossref_meta.get("influential_citations")
    if isinstance(influential, int):
        return influential

    paper = validation_result.get("paper") or {}
    cit_status = paper.get("citation_status") or {}
    if cit_status.get("counts_available"):
        counts = [
            cit_status.get(k)
            for k in ("supporting", "contrasting", "mentioning")
            if isinstance(cit_status.get(k), int)
        ]
        if counts:
            return sum(counts)
    return None


def audit_draft(
    text: str,
    memory: dict[str, Any] | None = None,
    verify_online: bool = False,
    email: str | None = None,
    semantic: bool = False,
    use_cache: bool = True,
) -> dict[str, Any]:
    """Audit extracted DOIs and author-year citations against thesis memory and optionally CrossRef."""
    dois_found = extract_dois(text)
    author_year_found = extract_author_year_citations(text)
    memory_entries = _iter_memory_buckets(memory) if memory is not None else []

    doi_checks: list[dict[str, Any]] = []
    citation_checks: list[dict[str, Any]] = []
    flags: list[dict[str, Any]] = []

    resolved_email = default_email(email)
    validate_fn = None
    if verify_online:
        from researchpilot.sources.crossref import validate_doi as validate_fn

    retracted_count = 0
    high_risk_count = 0
    untracked_count = 0

    for doi in dois_found:
        check: dict[str, Any] = {
            "doi": doi,
            "in_memory": False,
            "memory_status": None,
            "matched_title": None,
        }

        if memory is not None:
            status, matched_paper = _match_doi_in_memory(doi, memory_entries)
            if status and matched_paper is not None:
                check["in_memory"] = True
                check["memory_status"] = status
                check["matched_title"] = matched_paper.get("title")
                if status == "rejected":
                    flags.append(
                        {
                            "type": "rejected_in_memory",
                            "severity": "high",
                            "target": doi,
                            "message": f"DOI {doi} is marked as rejected in thesis memory.",
                        }
                    )
            else:
                check["memory_status"] = "untracked"
                untracked_count += 1
                flags.append(
                    {
                        "type": "untracked_in_memory",
                        "severity": "warning",
                        "target": doi,
                        "message": f"DOI {doi} is not tracked in thesis memory.",
                    }
                )

        if verify_online and validate_fn is not None:
            try:
                res = validate_fn(
                    doi,
                    email=resolved_email,
                    semantic=semantic,
                    use_cache=use_cache,
                )
                crossref_meta = res.get("crossref_metadata") or {}
                cit_ctx = res.get("citation_context") or {}
                retracted = bool(crossref_meta.get("retracted", False))
                risk_level = str(cit_ctx.get("risk_level") or "unknown")
                citation_count = _extract_citation_count(res)

                check.update(
                    {
                        "verified": True,
                        "retracted": retracted,
                        "risk_level": risk_level,
                        "citation_count": citation_count,
                        "error": None,
                    }
                )
                if retracted:
                    retracted_count += 1
                    flags.append(
                        {
                            "type": "retracted_doi",
                            "severity": "high",
                            "target": doi,
                            "message": f"DOI {doi} is flagged as retracted.",
                        }
                    )
                if risk_level == "high":
                    high_risk_count += 1
                    flags.append(
                        {
                            "type": "high_risk_doi",
                            "severity": "high",
                            "target": doi,
                            "message": f"DOI {doi} has high citation risk.",
                        }
                    )
            except Exception as exc:
                check.update(
                    {
                        "verified": False,
                        "retracted": False,
                        "risk_level": "unknown",
                        "citation_count": None,
                        "error": str(exc),
                    }
                )
                flags.append(
                    {
                        "type": "doi_verification_failed",
                        "severity": "warning",
                        "target": doi,
                        "message": f"Online verification failed for {doi}: {exc}",
                    }
                )

        doi_checks.append(check)

    for cite in author_year_found:
        c_check: dict[str, Any] = {
            "raw": cite["raw"],
            "author": cite["author"],
            "year": cite["year"],
            "in_memory": False,
            "memory_status": None,
            "matched_title": None,
        }
        if memory is not None:
            status, matched_paper = _match_citation_in_memory(cite, memory_entries)
            if status and matched_paper is not None:
                c_check["in_memory"] = True
                c_check["memory_status"] = status
                c_check["matched_title"] = matched_paper.get("title")
                if status == "rejected":
                    flags.append(
                        {
                            "type": "rejected_in_memory",
                            "severity": "high",
                            "target": cite["raw"],
                            "message": f"Citation ({cite['raw']}) matches a rejected paper in thesis memory.",
                        }
                    )
            else:
                c_check["memory_status"] = "untracked"
                untracked_count += 1
                flags.append(
                    {
                        "type": "untracked_in_memory",
                        "severity": "warning",
                        "target": cite["raw"],
                        "message": f"Citation ({cite['raw']}) is not tracked in thesis memory.",
                    }
                )
        citation_checks.append(c_check)

    return {
        "audited_at": utc_now_iso(),
        "dois_found": dois_found,
        "author_year_found": author_year_found,
        "doi_checks": doi_checks,
        "citation_checks": citation_checks,
        "flags": flags,
        "summary": {
            "total_dois": len(dois_found),
            "total_author_year": len(author_year_found),
            "retracted_count": retracted_count,
            "high_risk_count": high_risk_count,
            "untracked_count": untracked_count,
        },
    }
