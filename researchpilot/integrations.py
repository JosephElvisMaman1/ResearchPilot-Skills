"""Multi-IDE MCP and Skills integration generator/installer (stdlib only).

Supports: Antigravity, Claude Code, Cursor, VS Code, Windsurf, Gemini CLI, and Codex CLI.
"""
from __future__ import annotations

import json
import os
import re
import shutil
import sys
from pathlib import Path
from typing import Any

SUPPORTED_IDES = (
    "antigravity",
    "claude",
    "cursor",
    "vscode",
    "windsurf",
    "gemini",
    "codex",
)


def repo_root() -> Path:
    """Return the root directory of the ResearchPilot repository."""
    return Path(__file__).resolve().parents[1]


def _default_home(home: Path | None = None) -> Path:
    return Path(home) if home is not None else Path.home()


def _vscode_user_mcp_path(home: Path) -> Path:
    if sys.platform == "win32":
        appdata = os.environ.get("APPDATA")
        if appdata:
            return Path(appdata) / "Code" / "User" / "mcp.json"
        return home / "AppData" / "Roaming" / "Code" / "User" / "mcp.json"
    if sys.platform == "darwin":
        return home / "Library" / "Application Support" / "Code" / "User" / "mcp.json"
    return home / ".config" / "Code" / "User" / "mcp.json"


def get_ide_paths(
    ide: str,
    home: Path | None = None,
    workspace: Path | None = None,
) -> dict[str, Any]:
    """Return target MCP config path, format, root key, and skills directory for an IDE."""
    h = _default_home(home)
    ws = Path(workspace) if workspace is not None else None

    if ide == "antigravity":
        return {
            "ide": "antigravity",
            "config_path": (ws / ".agent" / "mcp_config.json") if ws else (h / ".gemini" / "antigravity" / "mcp_config.json"),
            "format": "json",
            "root_key": "mcpServers",
            "skills_dir": (ws / ".agent" / "skills") if ws else (h / ".gemini" / "antigravity" / "skills"),
        }
    if ide == "claude":
        return {
            "ide": "claude",
            "config_path": (ws / ".mcp.json") if ws else (h / ".claude.json"),
            "format": "json",
            "root_key": "mcpServers",
            "skills_dir": (ws / ".claude" / "skills") if ws else (h / ".claude" / "skills"),
        }
    if ide == "cursor":
        return {
            "ide": "cursor",
            "config_path": (ws / ".cursor" / "mcp.json") if ws else (h / ".cursor" / "mcp.json"),
            "format": "json",
            "root_key": "mcpServers",
            "skills_dir": (ws / ".cursor" / "skills") if ws else (h / ".cursor" / "skills"),
        }
    if ide == "vscode":
        return {
            "ide": "vscode",
            "config_path": (ws / ".vscode" / "mcp.json") if ws else _vscode_user_mcp_path(h),
            "format": "json",
            "root_key": "servers",
            "skills_dir": None,
        }
    if ide == "windsurf":
        return {
            "ide": "windsurf",
            "config_path": h / ".codeium" / "windsurf" / "mcp_config.json",
            "format": "json",
            "root_key": "mcpServers",
            "skills_dir": h / ".codeium" / "windsurf" / "skills",
        }
    if ide == "gemini":
        return {
            "ide": "gemini",
            "config_path": (ws / ".gemini" / "settings.json") if ws else (h / ".gemini" / "settings.json"),
            "format": "json",
            "root_key": "mcpServers",
            "skills_dir": (ws / ".gemini" / "skills") if ws else (h / ".gemini" / "skills"),
        }
    if ide == "codex":
        return {
            "ide": "codex",
            "config_path": h / ".codex" / "config.toml",
            "format": "toml",
            "root_key": "mcp_servers.researchpilot",
            "skills_dir": h / ".codex" / "skills",
        }
    raise ValueError(f"Unsupported IDE target {ide!r}. Choose from: {', '.join(SUPPORTED_IDES)}")


def build_mcp_server_entry(
    ide: str,
    python_cmd: str = "python3",
    project_root: Path | None = None,
    email: str | None = None,
) -> dict[str, Any]:
    """Build the ResearchPilot MCP server entry dictionary for a target IDE."""
    root = str(project_root or repo_root())
    env: dict[str, str] = {"PYTHONPATH": root}
    if email and email.strip():
        env["RESEARCHPILOT_EMAIL"] = email.strip()

    entry: dict[str, Any] = {
        "command": python_cmd,
        "args": ["-m", "researchpilot.mcp_server"],
        "env": env,
    }
    if ide == "vscode":
        return {"type": "stdio", **entry}
    return entry


def render_codex_toml_block(entry: dict[str, Any]) -> str:
    """Render a Codex CLI TOML section for [mcp_servers.researchpilot]."""
    cmd = json.dumps(entry["command"])
    args = ", ".join(json.dumps(a) for a in entry["args"])
    lines = [
        "[mcp_servers.researchpilot]",
        f"command = {cmd}",
        f"args = [{args}]",
    ]
    env = entry.get("env") or {}
    if env:
        lines.append("")
        lines.append("[mcp_servers.researchpilot.env]")
        for k, v in env.items():
            lines.append(f"{k} = {json.dumps(v)}")
    return "\n".join(lines) + "\n"


def _merge_json_config(path: Path, root_key: str, entry: dict[str, Any]) -> dict[str, Any]:
    if path.exists():
        existing = json.loads(path.read_text(encoding="utf-8"))
        if not isinstance(existing, dict):
            raise ValueError(f"Existing config {path} is not a JSON object.")
    else:
        existing = {}

    servers = existing.get(root_key)
    if servers is None:
        servers = {}
    if not isinstance(servers, dict):
        raise ValueError(f"Existing '{root_key}' in {path} is not a JSON object.")

    merged = dict(existing)
    merged_servers = dict(servers)
    merged_servers["researchpilot"] = entry
    merged[root_key] = merged_servers
    return merged


def _merge_codex_toml(existing_text: str, block: str) -> str:
    cleaned = re.sub(
        r"(?ms)^\[mcp_servers\.researchpilot(?:\.env)?\][^\[]*",
        "",
        existing_text,
    ).rstrip()
    if cleaned:
        return cleaned + "\n\n" + block
    return block


def install_skills_to_dir(
    skills_dir: Path,
    source_dir: Path | None = None,
    apply: bool = False,
) -> list[str]:
    """Copy methodological skills from plugin/skills/ into a target skills directory."""
    src_root = source_dir or (repo_root() / "plugin" / "skills")
    if not src_root.exists():
        raise FileNotFoundError(f"Methodological skills directory not found: {src_root}")

    installed: list[str] = []
    for skill_dir in sorted(p for p in src_root.iterdir() if p.is_dir() and (p / "SKILL.md").exists()):
        dest = skills_dir / skill_dir.name
        if apply:
            dest.parent.mkdir(parents=True, exist_ok=True)
            if dest.exists():
                shutil.rmtree(dest)
            shutil.copytree(skill_dir, dest)
        installed.append(skill_dir.name)
    return installed


def install_ide_integration(
    ide: str,
    *,
    apply: bool = False,
    install_skills: bool = False,
    python_cmd: str = "python3",
    project_root: Path | None = None,
    email: str | None = None,
    home: Path | None = None,
    workspace: Path | None = None,
) -> dict[str, Any]:
    """Preview (dry-run) or apply ResearchPilot MCP + optional skills integration for an IDE."""
    spec = get_ide_paths(ide, home=home, workspace=workspace)
    config_path: Path = spec["config_path"]
    entry = build_mcp_server_entry(
        ide,
        python_cmd=python_cmd,
        project_root=project_root,
        email=email,
    )

    backup_path: str | None = None
    if spec["format"] == "json":
        merged = _merge_json_config(config_path, spec["root_key"], entry)
        rendered = json.dumps(merged, indent=2) + "\n"
    else:
        block = render_codex_toml_block(entry)
        existing_text = config_path.read_text(encoding="utf-8") if config_path.exists() else ""
        rendered = _merge_codex_toml(existing_text, block)

    if apply:
        config_path.parent.mkdir(parents=True, exist_ok=True)
        if config_path.exists():
            bak = config_path.with_suffix(config_path.suffix + ".bak")
            shutil.copy2(config_path, bak)
            backup_path = str(bak)
        config_path.write_text(rendered, encoding="utf-8")

    skills_installed: list[str] = []
    skills_target: str | None = None
    if install_skills and spec["skills_dir"] is not None:
        skills_dir: Path = spec["skills_dir"]
        skills_target = str(skills_dir)
        skills_installed = install_skills_to_dir(
            skills_dir,
            source_dir=(project_root or repo_root()) / "plugin" / "skills",
            apply=apply,
        )

    return {
        "ide": ide,
        "applied": apply,
        "config_path": str(config_path),
        "backup_path": backup_path,
        "format": spec["format"],
        "entry": entry,
        "preview": rendered,
        "skills_dir": skills_target,
        "skills_installed": skills_installed,
    }


def install_all_integrations(
    targets: list[str],
    *,
    apply: bool = False,
    install_skills: bool = False,
    python_cmd: str = "python3",
    project_root: Path | None = None,
    email: str | None = None,
    home: Path | None = None,
    workspace: Path | None = None,
) -> list[dict[str, Any]]:
    """Run install_ide_integration across one or more IDE targets (supports 'all')."""
    expanded: list[str] = []
    for t in targets:
        if t == "all":
            expanded.extend(SUPPORTED_IDES)
        else:
            expanded.append(t)

    seen: set[str] = set()
    results: list[dict[str, Any]] = []
    for ide in expanded:
        if ide in seen:
            continue
        seen.add(ide)
        results.append(
            install_ide_integration(
                ide,
                apply=apply,
                install_skills=install_skills,
                python_cmd=python_cmd,
                project_root=project_root,
                email=email,
                home=home,
                workspace=workspace,
            )
        )
    return results
