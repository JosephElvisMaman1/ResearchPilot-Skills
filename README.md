# ResearchPilot

> 9 AI agent skills that navigate academic research — from evidence search to citation validation to structured drafts.

[![CI](https://github.com/JosephElvisMaman1/ResearchPilot-Skills/actions/workflows/ci.yml/badge.svg)](https://github.com/JosephElvisMaman1/ResearchPilot-Skills/actions/workflows/ci.yml)
[![Python](https://img.shields.io/badge/python-3.9%2B-3b82f6)](https://python.org)
[![License](https://img.shields.io/badge/license-MIT-10b981)](LICENSE)
[![No subscriptions required](https://img.shields.io/badge/tier%201-no%20subscriptions-0f766e)](docs/free-tools.md)
[![Skills](https://img.shields.io/badge/skills-9-8b5cf6)](skills/)

ResearchPilot is a suite of 9 agent skills that turn academic research platforms into structured, reproducible workflows. Evidence cards flow from search to citation validation to literature expansion to structured notes — with a shared paper schema across every step.

Works in Claude Code, Codex, and Gemini CLI. No subscriptions required for Tier 1 skills.

---

## Why This Exists

Academic research tools are powerful individually, but each one returns data in a different format. Moving from a Consensus search to a Scite validation to a ResearchRabbit expansion meant manually re-formatting data at every step.

This project solves that with:

- **A shared paper schema** — one normalized object moves through every skill
- **Two parallel tiers** — free APIs (no account needed) and premium platforms (for unique features)
- **Automatic fallback** — the router tries the platform skill first, falls back to the free API version if blocked
- **Cross-agent compatibility** — works in Claude Code, Codex, Gemini CLI, or any agent that can run Python

---

## Architecture

```mermaid
flowchart TD
    Q["Research question"] --> R["thesis-research-router"]

    R -->|Tier 1 API — free| OA["thesis-openalex-search"]
    R -->|Tier 1 API — free| CR["thesis-crossref-validate"]
    R -->|Tier 1 API — free| OE["thesis-openalex-expand"]

    R -->|Tier 3-4 — platform| CS["thesis-consensus-search"]
    R -->|Tier 3-4 — platform| SV["thesis-scite-validate"]
    R -->|Tier 3-4 — platform| RR["thesis-researchrabbit-expand"]
    R -->|Tier 3-4 — platform| SS["thesis-scispace-explain"]
    R -->|Tier 3-4 — platform| JD["thesis-jenni-draft"]

    CS -->|blocked| OA
    SV -->|blocked| CR
    RR -->|blocked| OE

    OA --> M["Thesis memory\nschemas/thesis-memory.schema.json"]
    CR --> M
    OE --> M
    M --> JD
```

---

## Skill Suite

### Tier 1 — Free APIs (no browser, no account)

These work on any machine with Python 3.9+. No `pip install` required.

| Skill | Purpose | API |
| --- | --- | --- |
| [`thesis-openalex-search`](skills/thesis-openalex-search/SKILL.md) | Evidence search across 250M+ academic papers | [OpenAlex](https://openalex.org) |
| [`thesis-crossref-validate`](skills/thesis-crossref-validate/SKILL.md) | Citation count, DOI verification, retraction check | [CrossRef](https://crossref.org) + [Semantic Scholar](https://semanticscholar.org) |
| [`thesis-openalex-expand`](skills/thesis-openalex-expand/SKILL.md) | Forward/backward citation graph, author clusters | [OpenAlex](https://openalex.org) |

```bash
# Run directly — no pip install needed
python scripts/api/openalex_search.py "cognitive load theory online learning outcomes"
python scripts/api/crossref_validate.py "10.1037/0033-2909.86.2.420" --semantic
python scripts/api/openalex_expand.py "10.1037/0033-2909.86.2.420" --direction both
```

### Tier 3–4 — Platform Skills (browser or account)

These use the unique features of each academic platform. Each skill falls back to its Tier 1 equivalent when blocked.

| Skill | Purpose | Unique feature | Fallback |
| --- | --- | --- | --- |
| [`thesis-consensus-search`](skills/thesis-consensus-search/SKILL.md) | Evidence search with AI synthesis | Consensus AI overview | `thesis-openalex-search` |
| [`thesis-scite-validate`](skills/thesis-scite-validate/SKILL.md) | Citation validation with Smart Citations | Supporting vs contrasting breakdown | `thesis-crossref-validate` |
| [`thesis-researchrabbit-expand`](skills/thesis-researchrabbit-expand/SKILL.md) | Visual literature map | Interactive cluster view | `thesis-openalex-expand` |
| [`thesis-scispace-explain`](skills/thesis-scispace-explain/SKILL.md) | Paper explanation from PDF or DOI | AI-guided reading | Explain from abstract (Claude) |
| [`thesis-jenni-draft`](skills/thesis-jenni-draft/SKILL.md) | Academic prose drafting | Citation-aware writing workspace | Draft from evidence cards (Claude) |

### Orchestrator

| Skill | Purpose |
| --- | --- |
| [`thesis-research-router`](skills/thesis-research-router/SKILL.md) | Detects available tiers, routes tasks, applies fallbacks, pipelines results |

---

## Quick Start

### Tier 1 — Works immediately (no setup)

```bash
git clone https://github.com/JosephElvisMaman1/ResearchPilot-Skills.git
cd ResearchPilot-Skills
python scripts/api/openalex_search.py "your thesis question" --per-page 10
```

### Tier 2 — Playwright browser (free, one-time setup)

```bash
pip install playwright
playwright install chromium
python scripts/browser/consensus_search.py "your thesis question" --headed
python scripts/browser/scite_public.py "10.xxxx/xxxxx" --headed
```

### Tier 3 — Claude Code (Chrome MCP, built-in)

Install the skills and use them directly in your Claude Code session:

```text
Install this skill: https://github.com/JosephElvisMaman1/ResearchPilot-Skills/tree/main/skills/thesis-openalex-search
```

### Tier 4 — BrowserAct (optional)

See [BrowserAct setup](docs/setup-browseract.md) for persistent browser profiles and Skill Forge.

---

## Install All Skills

Install every skill in one pass using the skill installer:

```bash
# Tier 1 — free API skills
python ~/.codex/skills/.system/skill-installer/scripts/install-skill-from-github.py \
  --url https://github.com/JosephElvisMaman1/ResearchPilot-Skills/tree/main/skills/thesis-openalex-search
python ~/.codex/skills/.system/skill-installer/scripts/install-skill-from-github.py \
  --url https://github.com/JosephElvisMaman1/ResearchPilot-Skills/tree/main/skills/thesis-crossref-validate
python ~/.codex/skills/.system/skill-installer/scripts/install-skill-from-github.py \
  --url https://github.com/JosephElvisMaman1/ResearchPilot-Skills/tree/main/skills/thesis-openalex-expand

# Platform skills
python ~/.codex/skills/.system/skill-installer/scripts/install-skill-from-github.py \
  --url https://github.com/JosephElvisMaman1/ResearchPilot-Skills/tree/main/skills/thesis-consensus-search
python ~/.codex/skills/.system/skill-installer/scripts/install-skill-from-github.py \
  --url https://github.com/JosephElvisMaman1/ResearchPilot-Skills/tree/main/skills/thesis-scite-validate
python ~/.codex/skills/.system/skill-installer/scripts/install-skill-from-github.py \
  --url https://github.com/JosephElvisMaman1/ResearchPilot-Skills/tree/main/skills/thesis-researchrabbit-expand
python ~/.codex/skills/.system/skill-installer/scripts/install-skill-from-github.py \
  --url https://github.com/JosephElvisMaman1/ResearchPilot-Skills/tree/main/skills/thesis-scispace-explain
python ~/.codex/skills/.system/skill-installer/scripts/install-skill-from-github.py \
  --url https://github.com/JosephElvisMaman1/ResearchPilot-Skills/tree/main/skills/thesis-jenni-draft

# Orchestrator
python ~/.codex/skills/.system/skill-installer/scripts/install-skill-from-github.py \
  --url https://github.com/JosephElvisMaman1/ResearchPilot-Skills/tree/main/skills/thesis-research-router
```

---

## Shared Output Format

Every paper-bearing skill normalizes results to [`schemas/paper.schema.json`](schemas/paper.schema.json):

```json
{
  "title": "Cognitive Load Theory and Instructional Design",
  "authors": ["J. Sweller"],
  "year": 1994,
  "doi": "10.1037/0033-2909.86.2.420",
  "url": "https://openalex.org/W...",
  "abstract": "...",
  "claims": ["Reducing extraneous cognitive load improves learning outcomes."],
  "methods": ["theoretical review"],
  "limitations": ["Empirical validation required across diverse learning contexts."],
  "citation_status": {
    "counts_available": true,
    "supporting": null,
    "contrasting": null,
    "mentioning": 42
  },
  "decision": "keep",
  "notes": "Foundational paper for cognitive load research."
}
```

`decision` is always one of `keep`, `maybe`, or `reject`. Papers flow between skills via this shared object.

### Schema Map

| Output type | Schema |
| --- | --- |
| OpenAlex evidence card | [`schemas/openalex-search.schema.json`](schemas/openalex-search.schema.json) |
| CrossRef validation result | [`schemas/crossref-validate.schema.json`](schemas/crossref-validate.schema.json) |
| OpenAlex expansion result | [`schemas/openalex-expand.schema.json`](schemas/openalex-expand.schema.json) |
| Consensus evidence card | [`schemas/evidence-card.schema.json`](schemas/evidence-card.schema.json) |
| SciSpace explanation | [`schemas/scispace-explain.schema.json`](schemas/scispace-explain.schema.json) |
| Scite validation result | [`schemas/scite-validate.schema.json`](schemas/scite-validate.schema.json) |
| Jenni draft output | [`schemas/jenni-draft.schema.json`](schemas/jenni-draft.schema.json) |
| Router pipeline result | [`schemas/router-output.schema.json`](schemas/router-output.schema.json) |
| Session memory | [`schemas/thesis-memory.schema.json`](schemas/thesis-memory.schema.json) |
| Shared paper object | [`schemas/paper.schema.json`](schemas/paper.schema.json) |

---

## Example Workflows

### Codex / Gemini CLI — no accounts needed

```text
Run: python scripts/api/openalex_search.py "spaced repetition long-term retention adult learners"
Parse the JSON. Show me the top 5 papers sorted by cited_by_count.
For each paper with a DOI, run: python scripts/api/crossref_validate.py <DOI>
Summarize the evidence and flag any paper with risk_level high or retracted true.
```

### Claude Code — full pipeline with fallback

```text
Use thesis-research-router with this question:
"Does spaced repetition improve long-term retention in adult learners?"
Run the full evidence pipeline. Use API skills if platform skills are blocked.
Show me the final evidence cards and any gaps.
```

### Single validation check

```text
Use thesis-crossref-validate to check if this paper is safe to cite:
DOI: 10.1037/0033-2909.86.2.420
Also run --semantic to get the influential citation count from Semantic Scholar.
```

---

## Using with Different AI Agents

| Agent | Recommended approach |
| --- | --- |
| **Claude Code** | Install skills + use Skill tool. Chrome MCP available natively (Tier 3). |
| **Codex** | Run `scripts/api/*.py` via bash. Install skills for structured workflow. |
| **Gemini CLI** | Run `scripts/api/*.py` via bash or shell tool. |
| **Any agent with HTTP** | Call OpenAlex/CrossRef APIs directly. Endpoints in each SKILL.md. |
| **No network** | Use generic mode — each skill produces a research plan. |

---

## Repository Structure

```
skills/
  thesis-openalex-search/         Tier 1 — free evidence search
  thesis-crossref-validate/       Tier 1 — free citation validation
  thesis-openalex-expand/         Tier 1 — free literature expansion
  thesis-consensus-search/        Tier 3-4 — Consensus platform
  thesis-scite-validate/          Tier 3-4 — Scite Smart Citations
  thesis-researchrabbit-expand/   Tier 3-4 — ResearchRabbit maps
  thesis-scispace-explain/        Tier 3-4 — SciSpace paper explanation
  thesis-jenni-draft/             Tier 3-4 — Jenni academic drafting
  thesis-research-router/         Orchestrator — routes and falls back
  _blueprints/                    Historical design records (graduated)

schemas/                          Shared JSON contracts for all outputs
scripts/
  api/                            Python scripts — stdlib only, no pip needed
  browser/                        Playwright scripts — pip install playwright
docs/                             Setup, design decisions, validation log
examples/                         Safe sample outputs with real data
```

---

## Development

```bash
# Validate repo structure and schemas
python scripts/validate_repo.py

# Check skill trigger coverage
python scripts/test_skill_prompts.py

# Process evidence cards
python scripts/dedupe_by_doi.py examples/sample-output.json
python scripts/export_markdown.py examples/sample-output.json
python scripts/export_bibtex.py examples/sample-output.json
```

---

## Privacy and Security

This repository never stores:

- Browser cookies or login sessions
- API keys or passwords
- Private thesis notes or unpublished text
- Proprietary exports from paid academic tools

Every skill has explicit safety gates. When login, CAPTCHA, file upload, or paid-platform actions appear, skills pause and ask before proceeding. See [quality standards](docs/quality-standards.md).

---

## Upgrade Path

MVP skills have correct triggers, safety gates, output contracts, and generic-mode behavior. Site-specific automation can be upgraded after real BrowserAct Skill Forge exploration.

Only replace generic behavior after producing:

- Recorded exploration notes with private data redacted
- Stable selectors, DOM steps, or network observations
- Sample output using synthetic or anonymized data
- Fallback behavior for login, CAPTCHA, paywall, and layout changes

See [BrowserAct validation log](docs/browseract-validation-log.md) for current platform status.

---

## Background

Built out of frustration with academic research workflows. Each platform returns data in a different format — moving from a Consensus search to Scite validation to ResearchRabbit expansion meant manually reformatting evidence at every step. This suite normalizes that pipeline into a shared paper schema that any AI agent can move through from search to citation to draft.

---

## License

MIT — see [LICENSE](LICENSE).
