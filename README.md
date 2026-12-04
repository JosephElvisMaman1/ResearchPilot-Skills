<p align="center">
  <img src="assets/hero-researchpilot.png" alt="ResearchPilot v2 — Zero-dependency academic research engine, stdio MCP server, and 9 methodological skills" width="100%" />
</p>

<p align="center">
  <a href="https://github.com/JosephElvisMaman1/ResearchPilot-Skills/actions/workflows/ci.yml"><img src="https://github.com/JosephElvisMaman1/ResearchPilot-Skills/actions/workflows/ci.yml/badge.svg" alt="CI" /></a>
  <img src="https://img.shields.io/badge/python-3.9%2B-3b82f6?style=flat" alt="Python 3.9+" />
  <img src="https://img.shields.io/badge/dependencies-0%20(stdlib)-14b8a6?style=flat" alt="Zero Dependencies" />
  <img src="https://img.shields.io/badge/MCP%20tools-7-8b5cf6?style=flat" alt="7 MCP Tools" />
  <img src="https://img.shields.io/badge/skills-9%20v2%20%2B%209%20legacy-0f766e?style=flat" alt="9 Methodological Skills + 9 Legacy Skills" />
  <img src="https://img.shields.io/badge/tests-46%20passing-10b981?style=flat" alt="46 Passing Tests" />
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-64748b?style=flat" alt="MIT License" /></a>
</p>

<p align="center">
  <a href="#live-proof-in-openai-codex-cli">Live Codex Proof</a> ·
  <a href="#60-second-quick-start">60-Second Setup</a> ·
  <a href="#agent-prompt-cookbook">Prompt Cookbook</a> ·
  <a href="#the-9-methodological-skills">9 Skills</a> ·
  <a href="#mcp-server--7-typed-tools">7 MCP Tools</a> ·
  <a href="#architecture">Architecture</a> ·
  <a href="#development--verification">Verification</a>
</p>

---

**ResearchPilot v2** is an evidence-grounded academic research runtime for AI coding agents. It bundles a **zero-dependency Python 3.9+ engine**, a **stdio JSON-RPC 2.0 MCP server** (7 typed tools), and **9 methodological skills** (`plugin/skills/`) that work natively in **Codex CLI**, **Antigravity**, **Claude Code**, **Cursor**, **VS Code**, **Windsurf**, and **Gemini CLI**.

### What It Prevents

| Common Failure in AI Literature Workflows | ResearchPilot v2 Guarantee | Enforcing Gate / Tool |
| --- | --- | --- |
| **Hallucinated or retracted citations** slip into thesis drafts | Every DOI is verified live via CrossRef + Semantic Scholar and checked against screening memory before citing | `research_validate`, `research_audit_draft`, `$citation-audit`, `$claim-verifier` |
| **Screening state evaporates** between agent turns or sessions | All candidates persist in `thesis-memory.json` (`keep`, `maybe`, `reject`) with criteria notes and PRISMA-lite counts | `thesis_memory_manage`, `$literature-review`, `$evidence-matrix` |
| **Brittle scrapers & dependency hell** break reproducible setups | Runs purely on Python 3.9+ stdlib with federated OpenAlex + arXiv search, Unpaywall OA PDFs, retry/backoff, and a 24h disk cache | `research_search`, `research_expand`, `research_open_access` |

---

## Live Proof in OpenAI Codex CLI

Captured directly on Windows 11 Terminal running **OpenAI Codex CLI `v0.167.0`** connected to `researchpilot.mcp_server` over stdio with all 9 methodological skills installed in `~/.codex/skills/`.

### 1. Federated Search & PRISMA-Lite Screening (`$literature-review`)

Codex loads `literature-review/SKILL.md` + `references/quality-check.md`, queries live **OpenAlex + arXiv** via `research_search`, initializes `thesis-memory.json`, records `keep` / `maybe` / `reject` screening decisions with methodological rationales, exports the accepted-only matrix, and enforces the pre-citation audit gate.

<p align="center">
  <img src="assets/codex-literature-review.png" alt="Real Windows Terminal capture of OpenAI Codex CLI executing the literature-review skill against live OpenAlex and arXiv APIs via ResearchPilot MCP" width="100%" />
</p>

### 2. Anti-Hallucination Draft Audit (`$citation-audit` + `$claim-verifier`)

Auditing a manuscript excerpt (`draft.md`) against `thesis-memory.json` and live **CrossRef**: Codex verifies genuine DOIs (`2,659` and `20,445` citations), blocks a previously excluded study (`rejected_in_memory`), catches a fabricated DOI (`HTTP 404` → `doi_verification_failed`), and flags an invented `(Phantom et al., 2026)` citation (`untracked_in_memory`).

<p align="center">
  <img src="assets/codex-citation-audit.png" alt="Real Windows Terminal capture of OpenAI Codex CLI executing citation-audit and claim-verifier on draft.md against thesis-memory.json and live CrossRef" width="100%" />
</p>

### 3. Codex MCP Registration, 9 Skills Installed & 46-Test Verification

Live verification of `codex mcp get researchpilot`, all 9 methodological skills in `~/.codex/skills/`, repository schema/manifest validation, trigger coverage, and 46 passing unit/MCP protocol tests.

<p align="center">
  <img src="assets/codex-setup-verify.png" alt="Real Windows Terminal capture verifying Codex MCP registration, 9 installed ResearchPilot skills, repository validation, and 46 passing tests" width="100%" />
</p>

---

## 60-Second Quick Start

### Track A — Connect to Codex CLI, Antigravity, or Any Supported IDE

Clone the repository and run the non-destructive `install-ide` command. Without `--apply`, it runs a safe dry-run preview; with `--apply`, it merges cleanly into your existing IDE config and writes a `.bak` backup first.

```bash
git clone https://github.com/JosephElvisMaman1/ResearchPilot-Skills.git
cd ResearchPilot-Skills

# Preview first (safe dry-run)
python3 -m researchpilot install-ide --target codex --install-skills

# Apply for Codex CLI (registers [mcp_servers.researchpilot] + installs 9 skills)
python3 -m researchpilot install-ide --target codex --install-skills --apply

# Apply for Antigravity (registers MCP server + installs 9 skills)
python3 -m researchpilot install-ide --target antigravity --install-skills --apply
```

> **Windows tip:** Pass `--python python` (or the full path to your Python executable, e.g. `--python "C:\path\to\python.exe"`) so the MCP host avoids the Windows Store `python3` alias.

| IDE / Agent | Workspace Config Included | One-Command Installer Target |
| --- | --- | --- |
| **Codex CLI** | — (writes `~/.codex/config.toml`) | `--target codex --install-skills --apply` |
| **Antigravity** | [`.agent/mcp_config.json`](.agent/mcp_config.json) | `--target antigravity --install-skills --apply` |
| **Claude Code** | [`.mcp.json`](.mcp.json) + [`.claude-plugin/plugin.json`](.claude-plugin/plugin.json) | `--target claude --install-skills --apply` |
| **Cursor** | [`.cursor/mcp.json`](.cursor/mcp.json) | `--target cursor --install-skills --apply` |
| **VS Code (Copilot)** | [`.vscode/mcp.json`](.vscode/mcp.json) | `--target vscode --apply` |
| **Windsurf** | — (writes `~/.codeium/windsurf/mcp_config.json`) | `--target windsurf --install-skills --apply` |
| **Gemini CLI** | [`.gemini/settings.json`](.gemini/settings.json) | `--target gemini --install-skills --apply` |

See [`docs/ide-integrations.md`](docs/ide-integrations.md) for PowerShell commands and manual JSON/TOML snippets.

### Track B — Standalone Zero-Setup CLI

No `pip install` needed — invoke the package directly with Python 3.9+ stdlib (or `pip install -e .` if you prefer global `researchpilot` and `researchpilot-mcp` commands):

```bash
# Optional polite-pool email (recommended for OpenAlex/CrossRef; required for Unpaywall)
export RESEARCHPILOT_EMAIL="you@university.edu"

# 1. Federated search across OpenAlex + arXiv (deduplicated by DOI/title)
python3 -m researchpilot search "cognitive load theory online learning" --year-from 2018 --per-page 10 > search.json

# 2. Batch-validate DOIs (CrossRef retraction checks + Semantic Scholar + Unpaywall OA)
python3 -m researchpilot validate --from-json search.json --semantic --unpaywall > validated.json

# 3. Initialize Thesis Memory and record screening decisions
python3 -m researchpilot memory init thesis-memory.json --topic "Cognitive Load in Online Learning"
python3 -m researchpilot memory add thesis-memory.json validated.json
python3 -m researchpilot memory decide thesis-memory.json "10.1037/0033-2909.86.2.420" --decision keep --notes "Foundational reference"

# 4. Export accepted papers to PRISMA-lite Evidence Matrix, RIS (Zotero/Mendeley), or BibTeX
python3 -m researchpilot export thesis-memory.json --format matrix --only-accepted
python3 -m researchpilot export thesis-memory.json --format ris --only-accepted --output refs.ris
python3 -m researchpilot export thesis-memory.json --format bibtex --only-accepted --output refs.bib

# 5. Audit a manuscript draft against Thesis Memory + live CrossRef
python3 -m researchpilot audit draft.md --memory thesis-memory.json --verify-online
```

---

## Agent Prompt Cookbook

All 9 skills support both **English and Spanish** prompts and automatically prefer MCP tools with CLI fallback.

| Goal | Copy-Paste Prompt (Codex / Antigravity / Claude Code) |
| --- | --- |
| **Systematic Discovery** | `Use $literature-review to frame a PICO search on "RAG hallucination mitigation" (2023+), screen into thesis-memory.json, and export an accepted-only matrix.` |
| **Citation Snowballing** | `Use $citation-snowballing on DOI 10.1145/3703155 (both forward and backward) to surface key authors and candidate papers to add to thesis-memory.json.` |
| **Anti-Hallucination Audit** | `Use $citation-audit and $claim-verifier on draft.md against thesis-memory.json with online CrossRef verification; flag any retracted, rejected, or 404 citations.` |
| **Grounded Synthesis & Critique** | `Use $thesis-synthesis to draft Section 2.1 strictly from accepted_papers with a claim-to-DOI map, then run $peer-review-simulator as Reviewer #2.` |

---

## The 9 Methodological Skills

Every skill in [`plugin/skills/`](plugin/skills/) pairs an explicit academic protocol with a pre-finalization checklist (`references/quality-check.md`).

```mermaid
flowchart LR
    A["1. Frame & Discover\ngap-finder · literature-review\ncitation-snowballing"] --> B["2. Verify & Appraise\ncitation-audit\npaper-deep-read"]
    B --> C["3. Structure & Synthesize\nevidence-matrix\nthesis-synthesis"]
    C --> D["4. Audit & Defend\nclaim-verifier\npeer-review-simulator"]
```

| Phase | Skill | What It Does | Primary MCP Tools |
| --- | --- | --- | --- |
| **Discover** | [`gap-finder`](plugin/skills/gap-finder/SKILL.md) | PICO/FINER/PCC framing & defensible research gaps | `thesis_memory_manage`, `research_search` |
| **Discover** | [`literature-review`](plugin/skills/literature-review/SKILL.md) | Multi-source search, eligibility screening & memory persistence | `research_search`, `thesis_memory_manage` |
| **Discover** | [`citation-snowballing`](plugin/skills/citation-snowballing/SKILL.md) | Forward/backward citation traversal, key authors & concept clusters | `research_expand`, `thesis_memory_manage` |
| **Verify** | [`citation-audit`](plugin/skills/citation-audit/SKILL.md) | Batch DOI verification, retraction rejection gate & risk levels | `research_validate`, `research_audit_draft` |
| **Verify** | [`paper-deep-read`](plugin/skills/paper-deep-read/SKILL.md) | Critical appraisal from Unpaywall/arXiv OA PDFs or abstracts | `research_open_access`, `research_validate` |
| **Synthesize** | [`evidence-matrix`](plugin/skills/evidence-matrix/SKILL.md) | Comparative synthesis table + PRISMA-lite flow summary | `thesis_memory_manage`, `thesis_export` |
| **Synthesize** | [`thesis-synthesis`](plugin/skills/thesis-synthesis/SKILL.md) | Grounded academic prose from `accepted_papers` + `claim → DOI` map | `thesis_memory_manage`, `thesis_export` |
| **Audit** | [`claim-verifier`](plugin/skills/claim-verifier/SKILL.md) | Anti-hallucination audit for Markdown/LaTeX drafts vs CrossRef & memory | `research_audit_draft`, `research_validate` |
| **Defend** | [`peer-review-simulator`](plugin/skills/peer-review-simulator/SKILL.md) | Strict Q1 reviewer ("Reviewer #2") & thesis defense critique | `research_audit_draft`, `thesis_memory_manage` |

<details>
<summary><strong>Legacy Platform & Tier 1–4 Skills (<code>skills/</code> — 9 Skills, 100% Backwards Compatible)</strong></summary>

All 9 original skills in [`skills/`](skills/) and standalone scripts in [`scripts/api/`](scripts/api/) remain intact and fully supported:

| Tier | Skills | Notes |
| --- | --- | --- |
| **Tier 1 — Free APIs** | [`thesis-openalex-search`](skills/thesis-openalex-search/SKILL.md), [`thesis-crossref-validate`](skills/thesis-crossref-validate/SKILL.md), [`thesis-openalex-expand`](skills/thesis-openalex-expand/SKILL.md) | `scripts/api/*.py` delegate to `researchpilot.sources.*` with retry/backoff, disk cache & `--from-json` batch mode. |
| **Tier 2–4 — Platforms** | [`thesis-consensus-search`](skills/thesis-consensus-search/SKILL.md), [`thesis-scite-validate`](skills/thesis-scite-validate/SKILL.md), [`thesis-researchrabbit-expand`](skills/thesis-researchrabbit-expand/SKILL.md), [`thesis-scispace-explain`](skills/thesis-scispace-explain/SKILL.md), [`thesis-jenni-draft`](skills/thesis-jenni-draft/SKILL.md) | Optional Playwright (`scripts/browser/`), Chrome MCP, or BrowserAct (see [`docs/setup-browseract.md`](docs/setup-browseract.md)). |
| **Orchestrator** | [`thesis-research-router`](skills/thesis-research-router/SKILL.md) | Routes tasks across tiers with automatic fallback. |

</details>

---

## MCP Server & 7 Typed Tools

The stdio server (`python3 -m researchpilot.mcp_server`) speaks **JSON-RPC 2.0** (`protocolVersion: 2024-11-05`) with UTF-8/ASCII-safe framing across Windows, macOS, and Linux.

| MCP Tool | Purpose | CLI Equivalent |
| --- | --- | --- |
| `research_search` | Federated OpenAlex + arXiv search with metadata-preserving dedupe | `python3 -m researchpilot search` |
| `research_validate` | Single or batch DOI validation (CrossRef retractions + S2 influential cites) | `python3 -m researchpilot validate` |
| `research_expand` | Forward/backward citation snowballing, authors to watch & concepts | `python3 -m researchpilot expand` |
| `research_open_access` | Legal OA PDF & landing URL resolution via Unpaywall | `python3 -m researchpilot open-access` |
| `research_audit_draft` | Extract DOIs & `(Author, Year)` citations; audit memory & CrossRef online | `python3 -m researchpilot audit` |
| `thesis_memory_manage` | `init`, `add`, `decide`, `meta`, and `status` on `thesis-memory.json` | `python3 -m researchpilot memory` |
| `thesis_export` | Export evidence cards or memory to `bibtex`, `markdown`, `ris`, or `matrix` | `python3 -m researchpilot export` |

---

## Architecture

```mermaid
flowchart TD
    IDE["AI Agents & IDEs\nCodex CLI · Antigravity · Claude Code · Cursor · VS Code · Windsurf · Gemini CLI"]
    IDE --> SK["Methodological Skills v2\nplugin/skills/ (9 skills + quality gates)"]
    IDE --> MCP["Stdio MCP Server (JSON-RPC 2.0)\nresearchpilot/mcp_server.py"]
    IDE --> LEG["Legacy Skills\nskills/ (9 platform/API skills)"]

    SK --> MCP
    SK --> CLI["Unified CLI\npython3 -m researchpilot"]
    LEG --> CLI

    MCP --> CORE["Core Package: researchpilot/ (Python 3.9+ stdlib)"]
    CLI --> CORE

    CORE --> API["Free Open Science APIs\nOpenAlex · arXiv · CrossRef · Semantic Scholar · Unpaywall"]
    CORE --> MEM["Thesis Memory Store\nthesis-memory.json + PRISMA-lite stats"]
    CORE --> AUD["Draft Citation Auditor\nDOI + Author-Year extraction & verification"]
    CORE --> EXP["Exporters\nBibTeX · Markdown · RIS · Evidence Matrix"]
    CORE --> NET["HTTP Layer\nRetry/Backoff · 24h TTL Disk Cache"]
```

<details>
<summary><strong>Repository Map & Shared JSON Contracts</strong></summary>

```text
researchpilot/                 Zero-dependency core package (Python 3.9+ stdlib)
  common.py                    DOI normalization, HTTP retry/backoff, 24h TTL disk cache
  sources/                     openalex.py · crossref.py · arxiv.py · unpaywall.py
  search.py                    Federated OpenAlex + arXiv search & metadata-merging dedupe
  memory.py                    Thesis Memory CRUD + PRISMA-lite screening stats
  audit.py                     Draft citation extractor & anti-hallucination auditor
  exporters.py                 BibTeX · Markdown · RIS · PRISMA-lite Evidence Matrix
  cli.py                       Unified CLI (`python3 -m researchpilot`)
  integrations.py              Multi-IDE MCP & skills installer (`install-ide`)
  mcp_server.py                Stdio JSON-RPC 2.0 MCP server (7 typed tools)

plugin/skills/                 9 methodological skills v2 + quality checklists
skills/                        9 original platform/API skills (preserved untouched)
schemas/                       10 shared JSON Schema contracts (paper, thesis-memory, APIs)
scripts/                       Backwards-compatible wrappers, Playwright & repo validators
tests/                         46 offline unit, CLI, IDE & MCP protocol tests
assets/                        Hero banner & live Codex CLI Windows Terminal captures
docs/                          IDE integration guide, design system, quality standards & setup
```

Every paper-bearing tool and skill normalizes to [`schemas/paper.schema.json`](schemas/paper.schema.json) (`decision` is always `keep`, `maybe`, or `reject`) and persists screening state in [`schemas/thesis-memory.schema.json`](schemas/thesis-memory.schema.json).

</details>

---

## Development & Verification

```bash
# 1. Validate repo layout, JSON schemas, IDE configs, manifests, and both skill suites
python3 scripts/validate_repo.py

# 2. Verify legacy skill trigger coverage
python3 scripts/test_skill_prompts.py

# 3. Run all 46 unit, CLI, IDE installer, and MCP protocol tests (offline, mocked HTTP/XML)
python3 -m unittest discover -s tests -v

# 4. Smoke-test pipe utilities (accepts file path or '-' for stdin)
python3 scripts/dedupe_by_doi.py examples/sample-output.json | python3 scripts/export_bibtex.py -
```

### Environment Variables (Optional — see [`.env.example`](.env.example))

| Variable | Purpose |
| --- | --- |
| `RESEARCHPILOT_EMAIL` | Polite-pool email for OpenAlex/CrossRef; required for Unpaywall OA lookups |
| `RESEARCHPILOT_NO_CACHE=1` | Bypass local 24h HTTP disk cache (or pass `--no-cache`) |
| `RESEARCHPILOT_CACHE_DIR` | Custom disk cache directory (default: `~/.cache/researchpilot`) |

---

## Privacy, Security & License

This repository never stores browser cookies, login sessions, API keys, private thesis manuscripts, or proprietary exports. Every skill enforces explicit confirmation gates before transmitting unpublished draft text or interacting with authenticated platforms (see [`docs/quality-standards.md`](docs/quality-standards.md)).

Licensed under the **MIT License** — see [`LICENSE`](LICENSE).
