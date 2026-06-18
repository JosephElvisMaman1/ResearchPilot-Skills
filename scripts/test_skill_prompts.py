from __future__ import annotations

from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]

PROMPTS = {
    "thesis-consensus-search": "consensus evidence search research question papers",
    "thesis-scispace-explain": "scispace explain paper doi method limitations thesis",
    "thesis-scite-validate": "scite supporting contrasting mentioning safe cite",
    "thesis-researchrabbit-expand": "researchrabbit related papers authors clusters seed",
    "thesis-jenni-draft": "jenni draft literature review accepted evidence",
    "thesis-research-router": "thesis workflow evidence validate expand draft",
    "thesis-openalex-search": "openalex evidence papers api free search thesis",
    "thesis-crossref-validate": "crossref doi citation count validate risk free",
    "thesis-openalex-expand": "openalex expand citation graph seed related forward backward",
}


def main() -> None:
    for skill, terms in PROMPTS.items():
        skill_md = ROOT / "skills" / skill / "SKILL.md"
        text = skill_md.read_text(encoding="utf-8").lower()
        missing = [term for term in terms.split() if term not in text]
        if missing:
            raise SystemExit(f"{skill} trigger coverage missing: {', '.join(missing)}")
    print("Skill prompt coverage passed.")


if __name__ == "__main__":
    main()

