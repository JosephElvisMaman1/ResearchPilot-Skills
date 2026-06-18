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
]


def main() -> None:
    missing = [path for path in REQUIRED if not (ROOT / path).exists()]
    if missing:
        raise SystemExit("Missing required files:\n" + "\n".join(missing))

    for schema in (ROOT / "schemas").glob("*.json"):
        json.loads(schema.read_text(encoding="utf-8"))

    skill_dirs = [
        path
        for path in (ROOT / "skills").iterdir()
        if path.is_dir() and not path.name.startswith("_")
    ]
    if len(skill_dirs) < 9:
        raise SystemExit("Expected at least six installable skills.")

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

    sample = json.loads((ROOT / "examples/sample-output.json").read_text(encoding="utf-8"))
    if not sample.get("papers"):
        raise SystemExit("examples/sample-output.json must include at least one paper")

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
