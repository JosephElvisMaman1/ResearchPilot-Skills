"""Shared stdlib-only helpers for ResearchPilot API scripts."""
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

USER_AGENT = "ResearchPilot-Skills/1.0 (https://github.com/JosephElvisMaman1/ResearchPilot-Skills)"
_DOI_PREFIX_RE = re.compile(r"^(?:https?://(?:dx\.)?doi\.org/|doi:)", re.IGNORECASE)


def clean_doi(raw: str | None) -> str | None:
    """Normalize a DOI string by stripping whitespace and URL/scheme prefixes."""
    if not raw:
        return None
    cleaned = _DOI_PREFIX_RE.sub("", raw.strip()).strip()
    return cleaned or None


def default_email(cli_email: str | None = None) -> str | None:
    """Return CLI email or fall back to RESEARCHPILOT_EMAIL environment variable."""
    if cli_email and cli_email.strip():
        return cli_email.strip()
    env_email = os.environ.get("RESEARCHPILOT_EMAIL", "").strip()
    return env_email or None


def utc_now_iso() -> str:
    """Return current UTC timestamp in ISO-8601 format."""
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _cache_path(url: str) -> Path:
    cache_dir = Path(os.environ.get("RESEARCHPILOT_CACHE_DIR") or (Path.home() / ".cache" / "researchpilot"))
    digest = hashlib.sha256(url.encode("utf-8")).hexdigest()
    return cache_dir / f"{digest}.json"


def _read_cache(url: str, ttl: int) -> dict[str, Any] | None:
    if ttl <= 0 or os.environ.get("RESEARCHPILOT_NO_CACHE", "").strip() in {"1", "true", "yes"}:
        return None
    path = _cache_path(url)
    try:
        if not path.exists():
            return None
        if (time.time() - path.stat().st_mtime) > ttl:
            return None
        return json.loads(path.read_text(encoding="utf-8"))
    except OSError:
        return None
    except json.JSONDecodeError:
        return None


def _write_cache(url: str, data: dict[str, Any]) -> None:
    if os.environ.get("RESEARCHPILOT_NO_CACHE", "").strip() in {"1", "true", "yes"}:
        return
    path = _cache_path(url)
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
    except OSError:
        pass


def fetch_json(
    url: str,
    headers: dict[str, str] | None = None,
    timeout: int = 15,
    retries: int = 2,
    backoff: float = 1.0,
    use_cache: bool = True,
    cache_ttl: int = 86400,
) -> dict[str, Any]:
    """Fetch JSON from a URL with optional disk cache and retry/backoff on transient errors."""
    if use_cache:
        cached = _read_cache(url, cache_ttl)
        if cached is not None:
            return cached

    req_headers = {"User-Agent": USER_AGENT, **(headers or {})}
    last_exc: Exception | None = None

    for attempt in range(retries + 1):
        req = urllib.request.Request(url, headers=req_headers)
        try:
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                data = json.loads(resp.read().decode("utf-8"))
                if use_cache and cache_ttl > 0:
                    _write_cache(url, data)
                return data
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
