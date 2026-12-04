from __future__ import annotations

import json
import re
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


REQUIRED = [
    "README.md",
    "LICENSE",
    ".gitignore",
    ".env.example",
    ".github/workflows/ci.yml",
    "docs/setup-browseract.md",
    "docs/design-system.md",
    "docs/skill-build-process.md",
    "docs/testing.md",
    "schemas/paper.schema.json",
    "schemas/evidence-card.schema.json",
    "schemas/thesis-memory.schema.json",
    "schemas/scispace-explain.schema.json",
    "schemas/scite-validate.schema.json",
    "schemas/jenni-draft.schema.json",
    "schemas/router-output.schema.json",
    "schemas/openalex-search.schema.json",
    "schemas/crossref-validate.schema.json",
    "schemas/openalex-expand.schema.json",
    "docs/quality-standards.md",
    "docs/free-tools.md",
    "scripts/api/openalex_search.py",
    "scripts/api/crossref_validate.py",
    "scripts/api/openalex_expand.py",
    "scripts/browser/consensus_search.py",
    "scripts/browser/scite_public.py",
    "examples/sample-output.json",
    "scripts/test_skill_prompts.py",
    "pyproject.toml",
    ".mcp.json",
    ".claude-plugin/plugin.json",
    ".agent/mcp_config.json",
    ".cursor/mcp.json",
    ".vscode/mcp.json",
    ".gemini/settings.json",
    "docs/ide-integrations.md",
    "researchpilot/__init__.py",
    "researchpilot/cli.py",
    "researchpilot/integrations.py",
    "researchpilot/mcp_server.py",
    "researchpilot/memory.py",
    "researchpilot/audit.py",
    "researchpilot/exporters.py",
    "researchpilot/search.py",
    "researchpilot/sources/arxiv.py",
    "researchpilot/sources/unpaywall.py",
]


def main() -> None:
    missing = [path for path in REQUIRED if not (ROOT / path).exists()]
    if missing:
        raise SystemExit("Missing required files:\n" + "\n".join(missing))

    for schema in (ROOT / "schemas").glob("*.json"):
        schema_data = json.loads(schema.read_text(encoding="utf-8"))
        for key in ("$schema", "$id", "title", "type"):
            if key not in schema_data:
                raise SystemExit(f"Schema {schema.name} missing '{key}'")

    for rel_path, root_key in (
        (".mcp.json", "mcpServers"),
        (".agent/mcp_config.json", "mcpServers"),
        (".cursor/mcp.json", "mcpServers"),
        (".gemini/settings.json", "mcpServers"),
        (".vscode/mcp.json", "servers"),
    ):
        cfg = json.loads((ROOT / rel_path).read_text(encoding="utf-8"))
        if (
            not isinstance(cfg, dict)
            or not isinstance(cfg.get(root_key), dict)
            or not isinstance(cfg[root_key].get("researchpilot"), dict)
        ):
            raise SystemExit(f"{rel_path} must define {root_key}.researchpilot")

    plugin_data = json.loads((ROOT / ".claude-plugin/plugin.json").read_text(encoding="utf-8"))
    if not isinstance(plugin_data, dict):
        raise SystemExit(".claude-plugin/plugin.json must be a JSON object")
    for key in ("name", "version", "skills", "mcpServers"):
        if not plugin_data.get(key):
            raise SystemExit(f".claude-plugin/plugin.json missing '{key}'")

    skill_dirs = [
        path
        for path in (ROOT / "skills").iterdir()
        if path.is_dir() and not path.name.startswith("_")
    ]
    if len(skill_dirs) < 9:
        raise SystemExit("Expected at least nine installable skills.")

    for skill_dir in skill_dirs:
        skill_md = skill_dir / "SKILL.md"
        if not skill_md.exists():
            raise SystemExit(f"Missing SKILL.md in {skill_dir.relative_to(ROOT)}")
        content = skill_md.read_text(encoding="utf-8")
        if "[TODO" in content or "TODO:" in content:
            raise SystemExit(f"Template TODO left in {skill_md.relative_to(ROOT)}")
        match = re.match(r"^---\n(.*?)\n---", content, re.DOTALL)
        if not match:
            raise SystemExit(f"Invalid frontmatter in {skill_md.relative_to(ROOT)}")
        if f"name: {skill_dir.name}" not in match.group(1):
            raise SystemExit(f"Skill name mismatch in {skill_md.relative_to(ROOT)}")
        if not (skill_dir / "agents" / "openai.yaml").exists():
            raise SystemExit(f"Missing agents/openai.yaml in {skill_dir.relative_to(ROOT)}")

    plugin_skills_root = ROOT / "plugin" / "skills"
    if not plugin_skills_root.is_dir():
        raise SystemExit("Missing plugin/skills/ directory.")
    plugin_skill_dirs = [
        path
        for path in plugin_skills_root.iterdir()
        if path.is_dir() and not path.name.startswith("_")
    ]
    if len(plugin_skill_dirs) < 9:
        raise SystemExit("Expected at least nine plugin skill directories in plugin/skills/.")

    for skill_dir in plugin_skill_dirs:
        skill_md = skill_dir / "SKILL.md"
        if not skill_md.exists():
            raise SystemExit(f"Missing SKILL.md in {skill_dir.relative_to(ROOT)}")
        content = skill_md.read_text(encoding="utf-8")
        if "[TODO" in content or "TODO:" in content:
            raise SystemExit(f"Template TODO left in {skill_md.relative_to(ROOT)}")
        match = re.match(r"^---\n(.*?)\n---", content, re.DOTALL)
        if not match:
            raise SystemExit(f"Invalid frontmatter in {skill_md.relative_to(ROOT)}")
        if f"name: {skill_dir.name}" not in match.group(1):
            raise SystemExit(f"Skill name mismatch in {skill_md.relative_to(ROOT)}")
        if not (skill_dir / "references" / "quality-check.md").exists():
            raise SystemExit(f"Missing references/quality-check.md in {skill_dir.relative_to(ROOT)}")

    sample = json.loads((ROOT / "examples/sample-output.json").read_text(encoding="utf-8"))
    for req_key in ("query", "platform", "papers"):
        if not sample.get(req_key):
            raise SystemExit(f"examples/sample-output.json missing required '{req_key}'")
    for idx, paper in enumerate(sample["papers"]):
        if not isinstance(paper.get("title"), str) or not paper["title"].strip():
            raise SystemExit(f"examples/sample-output.json papers[{idx}] missing valid 'title'")
        if paper.get("decision") not in {"keep", "maybe", "reject"}:
            raise SystemExit(f"examples/sample-output.json papers[{idx}] invalid 'decision'")
        if "citation_status" in paper:
            cs = paper["citation_status"]
            if not isinstance(cs, dict):
                raise SystemExit(f"examples/sample-output.json papers[{idx}] invalid 'citation_status'")

    secret_assignment = re.compile(
        r"(?i)(password|cookie|secret|api[_-]?key|token)\s*[:=]\s*['\"]?[a-z0-9][a-z0-9._/-]{12,}"
    )
    for path in ROOT.rglob("*"):
        if path.is_file() and path.suffix.lower() in {".md", ".json", ".yml", ".yaml", ".py"}:
            text = path.read_text(encoding="utf-8", errors="ignore").lower()
            if path.name == ".env.example":
                continue
            if secret_assignment.search(text):
                raise SystemExit(f"Review possible secret assignment in {path.relative_to(ROOT)}")

    print("Repository validation passed.")


if __name__ == "__main__":
    main()
