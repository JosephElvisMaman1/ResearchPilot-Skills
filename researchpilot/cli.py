"""Unified command-line interface for ResearchPilot v2."""
from __future__ import annotations

import argparse
import json
import sys
import urllib.error
from pathlib import Path
from typing import Any

from researchpilot.audit import audit_draft
from researchpilot.exporters import export_papers
from researchpilot.integrations import SUPPORTED_IDES, install_all_integrations
from researchpilot.memory import (
    add_metadata,
    add_papers,
    get_summary,
    init_memory,
    load_memory,
    set_decision,
)
from researchpilot.search import federated_search
from researchpilot.sources.crossref import enrich_papers_json, validate_doi
from researchpilot.sources.openalex import expand_dois
from researchpilot.sources.unpaywall import enrich_open_access, lookup_open_access


def _configure_utf8_stdout() -> None:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")


def _print_json(data: Any) -> None:
    print(json.dumps(data, indent=2, ensure_ascii=False))


def _read_text_input(path_or_dash: str) -> str:
    if path_or_dash == "-":
        return sys.stdin.read()
    return Path(path_or_dash).read_text(encoding="utf-8")


def _read_json_input(path_or_dash: str) -> Any:
    raw = _read_text_input(path_or_dash)
    if not raw.strip():
        raise ValueError(f"Empty JSON input from {path_or_dash!r}.")
    return json.loads(raw)


def _extract_papers_list(payload: Any) -> list[dict[str, Any]]:
    if isinstance(payload, list):
        papers = payload
    elif isinstance(payload, dict) and isinstance(payload.get("papers"), list):
        papers = payload["papers"]
    else:
        raise ValueError(
            "Input JSON must be a list of papers or an evidence-card object with a 'papers' list."
        )

    for idx, item in enumerate(papers):
        if not isinstance(item, dict):
            raise ValueError(f"Paper entry at index {idx} must be a JSON object.")
    return papers


def build_parser() -> argparse.ArgumentParser:
    """Build and return the top-level ResearchPilot CLI argument parser."""
    parser = argparse.ArgumentParser(
        prog="researchpilot",
        description="ResearchPilot v2 academic research CLI (stdlib only).",
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    # search
    search_parser = subparsers.add_parser(
        "search",
        help="Federated search across OpenAlex and arXiv.",
    )
    search_parser.add_argument("query", help="Search query string.")
    search_parser.add_argument(
        "--sources",
        default="openalex,arxiv",
        help="Comma-separated list of sources (default: openalex,arxiv).",
    )
    search_parser.add_argument(
        "--year-from",
        type=int,
        default=2000,
        help="Minimum publication year (default: 2000).",
    )
    search_parser.add_argument(
        "--per-page",
        type=int,
        default=10,
        help="Results per source (default: 10).",
    )
    search_parser.add_argument(
        "--sort",
        choices=("cited_by_count", "publication_date"),
        default="cited_by_count",
        help="Sort order (default: cited_by_count).",
    )
    search_parser.add_argument(
        "--open-access",
        action="store_true",
        help="Filter for open-access works where supported.",
    )
    search_parser.add_argument(
        "--email",
        default=None,
        help="Contact email for polite API pools (or RESEARCHPILOT_EMAIL).",
    )
    search_parser.add_argument(
        "--no-cache",
        action="store_true",
        help="Bypass on-disk HTTP cache.",
    )

    # validate
    validate_parser = subparsers.add_parser(
        "validate",
        help="Validate a DOI or enrich an evidence-card JSON via CrossRef.",
    )
    validate_parser.add_argument(
        "doi",
        nargs="?",
        default=None,
        help="DOI to validate (omit when using --from-json).",
    )
    validate_parser.add_argument(
        "--from-json",
        default=None,
        help="Path to evidence-card JSON file, or '-' for stdin.",
    )
    validate_parser.add_argument(
        "--email",
        default=None,
        help="Contact email for polite API pools.",
    )
    validate_parser.add_argument(
        "--semantic",
        action="store_true",
        help="Also query Semantic Scholar for influential citation count.",
    )
    validate_parser.add_argument(
        "--unpaywall",
        action="store_true",
        help="In batch (--from-json) mode, also enrich open-access URLs via Unpaywall.",
    )
    validate_parser.add_argument(
        "--no-cache",
        action="store_true",
        help="Bypass on-disk HTTP cache.",
    )

    # expand
    expand_parser = subparsers.add_parser(
        "expand",
        help="Expand one or more seed DOIs via the OpenAlex citation graph.",
    )
    expand_parser.add_argument(
        "dois",
        nargs="+",
        help="One or more seed DOIs to expand.",
    )
    expand_parser.add_argument(
        "--direction",
        choices=("forward", "backward", "both"),
        default="both",
        help="Citation expansion direction (default: both).",
    )
    expand_parser.add_argument(
        "--per-page",
        type=int,
        default=20,
        help="Related works limit per direction (default: 20).",
    )
    expand_parser.add_argument(
        "--year-from",
        type=int,
        default=None,
        help="Optional minimum publication year filter.",
    )
    expand_parser.add_argument(
        "--email",
        default=None,
        help="Contact email for OpenAlex polite pool.",
    )
    expand_parser.add_argument(
        "--no-cache",
        action="store_true",
        help="Bypass on-disk HTTP cache.",
    )

    # open-access
    oa_parser = subparsers.add_parser(
        "open-access",
        help="Look up open-access URLs via Unpaywall for a DOI or evidence-card JSON.",
    )
    oa_parser.add_argument(
        "doi",
        nargs="?",
        default=None,
        help="DOI to look up (omit when using --from-json).",
    )
    oa_parser.add_argument(
        "--from-json",
        default=None,
        help="Path to evidence-card JSON file, or '-' for stdin.",
    )
    oa_parser.add_argument(
        "--email",
        default=None,
        help="Contact email required by Unpaywall (or RESEARCHPILOT_EMAIL).",
    )
    oa_parser.add_argument(
        "--no-cache",
        action="store_true",
        help="Bypass on-disk HTTP cache.",
    )

    # audit
    audit_parser = subparsers.add_parser(
        "audit",
        help="Audit citations and DOIs in a draft file or stdin.",
    )
    audit_parser.add_argument(
        "draft_path_or_dash",
        help="Path to draft file, or '-' for stdin.",
    )
    audit_parser.add_argument(
        "--memory",
        default=None,
        help="Optional path to thesis-memory.json.",
    )
    audit_parser.add_argument(
        "--verify-online",
        action="store_true",
        help="Verify extracted DOIs online against CrossRef.",
    )
    audit_parser.add_argument(
        "--semantic",
        action="store_true",
        help="Include Semantic Scholar influential citation lookups when verifying online.",
    )
    audit_parser.add_argument(
        "--email",
        default=None,
        help="Contact email for polite API pools.",
    )
    audit_parser.add_argument(
        "--no-cache",
        action="store_true",
        help="Bypass on-disk HTTP cache.",
    )

    # memory
    memory_parser = subparsers.add_parser(
        "memory",
        help="Manage thesis-memory.json state.",
    )
    memory_subparsers = memory_parser.add_subparsers(
        dest="memory_command",
        required=True,
    )

    mem_init = memory_subparsers.add_parser(
        "init",
        help="Initialize a new thesis-memory.json file.",
    )
    mem_init.add_argument("path", help="Target thesis-memory.json path.")
    mem_init.add_argument(
        "--topic",
        required=True,
        help="Research topic string.",
    )
    mem_init.add_argument(
        "--overwrite",
        action="store_true",
        help="Overwrite existing memory file if present.",
    )

    mem_add = memory_subparsers.add_parser(
        "add",
        help="Add papers from an evidence-card JSON or paper list to memory.",
    )
    mem_add.add_argument("path", help="Path to thesis-memory.json.")
    mem_add.add_argument(
        "input_json_or_dash",
        help="Path to input JSON file, or '-' for stdin.",
    )

    mem_decide = memory_subparsers.add_parser(
        "decide",
        help="Update screening decision and optional notes for a paper.",
    )
    mem_decide.add_argument("path", help="Path to thesis-memory.json.")
    mem_decide.add_argument(
        "identifier",
        help="Paper DOI, canonical key, or title.",
    )
    mem_decide.add_argument(
        "--decision",
        required=True,
        choices=("keep", "maybe", "reject"),
        help="Screening decision.",
    )
    mem_decide.add_argument(
        "--notes",
        default=None,
        help="Optional screening notes to append.",
    )

    mem_meta = memory_subparsers.add_parser(
        "meta",
        help="Append keywords, authors to watch, or open questions to memory.",
    )
    mem_meta.add_argument("path", help="Path to thesis-memory.json.")
    mem_meta.add_argument(
        "--keyword",
        action="append",
        dest="keywords",
        default=None,
        help="Keyword to add (repeatable).",
    )
    mem_meta.add_argument(
        "--author",
        action="append",
        dest="authors",
        default=None,
        help="Author to watch (repeatable).",
    )
    mem_meta.add_argument(
        "--question",
        action="append",
        dest="open_questions",
        default=None,
        help="Open research question to add (repeatable).",
    )

    mem_status = memory_subparsers.add_parser(
        "status",
        help="Print screening summary for thesis-memory.json.",
    )
    mem_status.add_argument("path", help="Path to thesis-memory.json.")

    # export
    export_parser = subparsers.add_parser(
        "export",
        help="Export evidence-card or thesis-memory JSON to BibTeX, Markdown, RIS, or matrix.",
    )
    export_parser.add_argument(
        "input_json_or_dash",
        help="Path to input JSON file, or '-' for stdin.",
    )
    export_parser.add_argument(
        "--format",
        choices=("bibtex", "markdown", "ris", "matrix"),
        default="bibtex",
        help="Output format (default: bibtex).",
    )
    export_parser.add_argument(
        "--only-accepted",
        action="store_true",
        help="Export only papers with decision 'keep' / accepted_papers.",
    )
    export_parser.add_argument(
        "--output",
        default=None,
        help="Optional output file path (defaults to stdout).",
    )

    # install-ide
    ide_parser = subparsers.add_parser(
        "install-ide",
        help="Preview or apply ResearchPilot MCP + skills configuration for AI IDEs/CLIs.",
    )
    ide_parser.add_argument(
        "--target",
        required=True,
        action="append",
        choices=(*SUPPORTED_IDES, "all"),
        help="Target IDE/agent (repeatable, or 'all').",
    )
    ide_parser.add_argument(
        "--apply",
        action="store_true",
        help="Write merged config files (default is safe dry-run preview).",
    )
    ide_parser.add_argument(
        "--install-skills",
        action="store_true",
        help="Also copy the 9 methodological skills from plugin/skills/ into the IDE skills folder.",
    )
    ide_parser.add_argument(
        "--python",
        dest="python_cmd",
        default="python3",
        help="Python executable for MCP server command (default: python3; use 'python' on Windows).",
    )
    ide_parser.add_argument(
        "--email",
        default=None,
        help="Optional RESEARCHPILOT_EMAIL to include in MCP server env.",
    )
    ide_parser.add_argument(
        "--workspace",
        default=None,
        help="Optional project workspace path to write workspace-local IDE config instead of global.",
    )

    return parser


def _handle_search(args: argparse.Namespace) -> int:
    sources = [s.strip() for s in (args.sources or "").split(",") if s.strip()]
    if not sources:
        raise ValueError("--sources must specify at least one source.")
    result = federated_search(
        query=args.query,
        sources=sources,
        year_from=args.year_from,
        per_page=args.per_page,
        sort=args.sort,
        open_access=args.open_access,
        email=args.email,
        use_cache=not args.no_cache,
    )
    _print_json(result)
    return 0


def _handle_validate(args: argparse.Namespace) -> int:
    use_cache = not args.no_cache
    if args.from_json is not None:
        payload = _read_json_input(args.from_json)
        if not isinstance(payload, dict):
            raise ValueError("--from-json input must be an evidence-card JSON object.")
        result = enrich_papers_json(
            payload,
            email=args.email,
            semantic=args.semantic,
            use_cache=use_cache,
        )
        if args.unpaywall:
            result = enrich_open_access(
                result,
                email=args.email,
                use_cache=use_cache,
            )
        _print_json(result)
        return 0

    if not args.doi:
        raise ValueError("Provide a DOI or --from-json.")
    result = validate_doi(
        args.doi,
        email=args.email,
        semantic=args.semantic,
        use_cache=use_cache,
    )
    _print_json(result)
    return 0


def _handle_expand(args: argparse.Namespace) -> int:
    result = expand_dois(
        dois=args.dois,
        direction=args.direction,
        per_page=args.per_page,
        year_from=args.year_from,
        email=args.email,
        use_cache=not args.no_cache,
    )
    _print_json(result)
    return 0


def _handle_open_access(args: argparse.Namespace) -> int:
    use_cache = not args.no_cache
    if args.from_json is not None:
        payload = _read_json_input(args.from_json)
        if not isinstance(payload, dict):
            raise ValueError("--from-json input must be an evidence-card JSON object.")
        result = enrich_open_access(
            payload,
            email=args.email,
            use_cache=use_cache,
        )
        _print_json(result)
        return 0

    if not args.doi:
        raise ValueError("Provide a DOI or --from-json.")
    result = lookup_open_access(
        args.doi,
        email=args.email,
        use_cache=use_cache,
    )
    _print_json(result)
    return 0


def _handle_audit(args: argparse.Namespace) -> int:
    text = _read_text_input(args.draft_path_or_dash)
    memory = load_memory(args.memory) if args.memory else None
    result = audit_draft(
        text=text,
        memory=memory,
        verify_online=args.verify_online,
        email=args.email,
        semantic=args.semantic,
        use_cache=not args.no_cache,
    )
    _print_json(result)
    return 0


def _handle_memory(args: argparse.Namespace) -> int:
    subcmd = args.memory_command
    if subcmd == "init":
        result = init_memory(args.path, topic=args.topic, overwrite=args.overwrite)
        _print_json(result)
        return 0
    if subcmd == "add":
        payload = _read_json_input(args.input_json_or_dash)
        papers = _extract_papers_list(payload)
        result = add_papers(args.path, papers)
        _print_json(result)
        return 0
    if subcmd == "decide":
        result = set_decision(
            args.path,
            args.identifier,
            decision=args.decision,
            notes=args.notes,
        )
        _print_json(result)
        return 0
    if subcmd == "meta":
        result = add_metadata(
            args.path,
            keywords=args.keywords,
            authors=args.authors,
            open_questions=args.open_questions,
        )
        _print_json(result)
        return 0
    if subcmd == "status":
        memory = load_memory(args.path)
        _print_json(get_summary(memory))
        return 0
    raise ValueError(f"Unknown memory subcommand: {subcmd!r}")


def _handle_export(args: argparse.Namespace) -> int:
    payload = _read_json_input(args.input_json_or_dash)
    if not isinstance(payload, dict):
        raise ValueError("Input JSON must be an evidence-card or thesis-memory object.")
    rendered = export_papers(
        payload,
        fmt=args.format,
        only_accepted=args.only_accepted,
    )
    if args.output:
        out_path = Path(args.output)
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(rendered, encoding="utf-8")
    else:
        sys.stdout.write(rendered)
    return 0


def _handle_install_ide(args: argparse.Namespace) -> int:
    results = install_all_integrations(
        args.target,
        apply=args.apply,
        install_skills=args.install_skills,
        python_cmd=args.python_cmd,
        email=args.email,
        workspace=Path(args.workspace) if args.workspace else None,
    )
    _print_json({"targets": results})
    return 0


def main(argv: list[str] | None = None) -> int:
    """Parse CLI arguments, execute the requested subcommand, and return an exit code."""
    _configure_utf8_stdout()
    parser = build_parser()
    args = parser.parse_args(argv)

    handlers = {
        "search": _handle_search,
        "validate": _handle_validate,
        "expand": _handle_expand,
        "open-access": _handle_open_access,
        "audit": _handle_audit,
        "memory": _handle_memory,
        "export": _handle_export,
        "install-ide": _handle_install_ide,
    }

    handler = handlers.get(args.command)
    if handler is None:
        print(f"Error: Unknown command {args.command!r}", file=sys.stderr)
        return 2

    try:
        return handler(args)
    except (
        ValueError,
        KeyError,
        FileExistsError,
        FileNotFoundError,
        OSError,
        json.JSONDecodeError,
        urllib.error.HTTPError,
        urllib.error.URLError,
        TimeoutError,
    ) as exc:
        msg = exc.args[0] if isinstance(exc, KeyError) and exc.args else str(exc)
        print(f"Error: {msg}", file=sys.stderr)
        return 1
