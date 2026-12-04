"""Shared stdlib-only HTTP, caching, DOI, and timestamp helpers for ResearchPilot."""
from __future__ import annotations

import hashlib
import json
import os
import re
import time
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

USER_AGENT = "ResearchPilot/2.0 (https://github.com/JosephElvisMaman1/ResearchPilot-Skills)"
_DOI_PREFIX_RE = re.compile(r"^(?:https?://(?:dx\.)?doi\.org/|doi:)", re.IGNORECASE)


def clean_doi(raw: str | None) -> str | None:
    """Normalize a DOI string by stripping whitespace and URL/scheme prefixes."""
    if not raw:
        return None
    cleaned = _DOI_PREFIX_RE.sub("", raw.strip()).strip().rstrip(".,;)")
    return cleaned or None


def paper_key(paper: dict[str, Any]) -> str:
    """Return a canonical deduplication key for a paper dict (DOI, arXiv ID, URL, or title)."""
    doi = clean_doi(paper.get("doi"))
    if doi:
        return f"doi:{doi.lower()}"
    arxiv_id = (paper.get("arxiv_id") or "").strip().lower()
    if arxiv_id:
        return f"arxiv:{arxiv_id}"
    url = (paper.get("url") or "").strip().lower()
    if url:
        return f"url:{url}"
    title = re.sub(r"\s+", " ", (paper.get("title") or "").strip().lower())
    return f"title:{title}" if title else ""


def default_email(cli_email: str | None = None) -> str | None:
    """Return CLI email or fall back to RESEARCHPILOT_EMAIL environment variable."""
    if cli_email and cli_email.strip():
        return cli_email.strip()
    env_email = os.environ.get("RESEARCHPILOT_EMAIL", "").strip()
    return env_email or None


def utc_now_iso() -> str:
    """Return current UTC timestamp in ISO-8601 format."""
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _cache_disabled() -> bool:
    return os.environ.get("RESEARCHPILOT_NO_CACHE", "").strip().lower() in {"1", "true", "yes"}


def _cache_path(url: str, ext: str = "json") -> Path:
    cache_dir = Path(os.environ.get("RESEARCHPILOT_CACHE_DIR") or (Path.home() / ".cache" / "researchpilot"))
    digest = hashlib.sha256(url.encode("utf-8")).hexdigest()
    return cache_dir / f"{digest}.{ext}"


def _read_cache_text(url: str, ttl: int, ext: str = "json") -> str | None:
    if ttl <= 0 or _cache_disabled():
        return None
    path = _cache_path(url, ext=ext)
    try:
        if not path.exists():
            return None
        if (time.time() - path.stat().st_mtime) > ttl:
            return None
        return path.read_text(encoding="utf-8")
    except OSError:
        return None


def _write_cache_text(url: str, text: str, ext: str = "json") -> None:
    if _cache_disabled():
        return
    path = _cache_path(url, ext=ext)
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
    except OSError:
        pass


def fetch_text(
    url: str,
    headers: dict[str, str] | None = None,
    timeout: int = 15,
    retries: int = 2,
    backoff: float = 1.0,
    use_cache: bool = True,
    cache_ttl: int = 86400,
    cache_ext: str = "txt",
) -> str:
    """Fetch UTF-8 text from a URL with optional disk cache and retry/backoff."""
    if use_cache:
        cached = _read_cache_text(url, cache_ttl, ext=cache_ext)
        if cached is not None:
            return cached

    req_headers = {"User-Agent": USER_AGENT, **(headers or {})}
    last_exc: Exception | None = None

    for attempt in range(retries + 1):
        req = urllib.request.Request(url, headers=req_headers)
        try:
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                text = resp.read().decode("utf-8", errors="replace")
                if use_cache and cache_ttl > 0:
                    _write_cache_text(url, text, ext=cache_ext)
                return text
        except urllib.error.HTTPError as exc:
            last_exc = exc
            if exc.code in {429, 500, 502, 503, 504} and attempt < retries:
                retry_after = exc.headers.get("Retry-After") if exc.headers else None
                delay = backoff * (2**attempt)
                if retry_after and retry_after.isdigit():
                    delay = max(delay, min(float(retry_after), 10.0))
                time.sleep(delay)
                continue
            raise
        except urllib.error.URLError as exc:
            last_exc = exc
            if attempt < retries:
                time.sleep(backoff * (2**attempt))
                continue
            raise

    assert last_exc is not None
    raise last_exc


def fetch_json(
    url: str,
    headers: dict[str, str] | None = None,
    timeout: int = 15,
    retries: int = 2,
    backoff: float = 1.0,
    use_cache: bool = True,
    cache_ttl: int = 86400,
) -> dict[str, Any]:
    """Fetch JSON from a URL with optional disk cache and retry/backoff."""
    raw = fetch_text(
        url,
        headers=headers,
        timeout=timeout,
        retries=retries,
        backoff=backoff,
        use_cache=use_cache,
        cache_ttl=cache_ttl,
        cache_ext="json",
    )
    return json.loads(raw)
