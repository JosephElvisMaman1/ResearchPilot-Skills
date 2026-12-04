---
name: gap-finder
description: "Two-mode research framing and literature gap discovery skill. Mode A (pre-search) turns a broad thesis idea into PICO, SPIDER, or PCC research questions and boolean queries for research_search. Mode B (post-screening) analyzes accepted_papers limitations and open_questions in thesis-memory.json to synthesize defensible, citation-backed research gaps. Use when the user asks to find research gaps, frame a thesis question, build a search strategy, or identify what is missing in screened literature (encontrar brechas de investigación, vacíos en la literatura, formular pregunta PICO SPIDER PCC, estrategia de búsqueda, problema de tesis)."
---

# Gap Finder

Operate in two complementary research-design modes: **Mode A (Pre-Search Framing)** to turn an early thesis idea into structured PICO/SPIDER/PCC questions and executable search queries, and **Mode B (Post-Screening Gap Synthesis)** to derive defensible, citation-backed research gaps from `thesis-memory.json`.

## 1. Purpose & When to Use

Use `gap-finder` at either end of the literature discovery cycle:

- **Mode A (Pre-Search / Research Framing)**:
  - User has a broad topic or nascent thesis idea and needs formal research questions (PICO, SPIDER, or PCC), inclusion/exclusion criteria, and boolean queries ready for `research_search`.
- **Mode B (Post-Screening / Literature Gap Discovery)**:
  - User already has `thesis-memory.json` populated with `accepted_papers` (`keep`), `maybe_papers`, and `open_questions`, and needs concrete, advisor-ready research gaps backed by specific studies and limitations.

## 2. Step-by-Step Methodological Workflow

### Mode A — Pre-Search Research Framing

1. **Select the question framework** matching the study paradigm:
   - **PICO** (*Population, Intervention/Exposure, Comparison, Outcome*): quantitative, experimental, clinical, or causal-effect reviews.
   - **SPIDER** (*Sample, Phenomenon of Interest, Design, Evaluation, Research type*): qualitative, interpretive, or mixed-methods inquiries.
   - **PCC** (*Population, Concept, Context*): scoping reviews, conceptual mapping, and emerging technology surveys.
2. **Decompose the broad idea**: Populate each framework slot explicitly, flagging ambiguous dimensions as questions to clarify with the user.
3. **Construct reproducible boolean search queries**: Create 2–3 query variants (broad scoping query, precision query, and synonyms/MeSH-style query) tailored for OpenAlex and arXiv.
4. **Execute an initial pilot search**: Run `research_search` (`sources: ["openalex", "arxiv"]`, `per_page: 10`, `year_from`) to verify query yield and terminology without fabricating paper counts.
5. **Initialize or update thesis memory**: Optionally initialize `thesis-memory.json` via `thesis_memory_manage` (`action: "init"`) and store `useful_keywords` and initial `open_questions` (`action: "meta"`).

### Mode B — Post-Screening Gap Synthesis

1. **Inspect `thesis-memory.json`**: Call `thesis_memory_manage` (`action: "status"`) and read `accepted_papers`, `maybe_papers`, and `open_questions`.
2. **Aggregate limitations, methods, and scope boundaries**: Cluster recurring limitations, unstudied populations/contexts, measurement weaknesses, and unresolved contradictions across `accepted_papers`.
3. **Check whether recent follow-ups closed any suspected gap**: For key seed DOIs in `accepted_papers`, optionally call `research_expand` (`direction: "forward"`, `year_from`) or run a targeted `research_search` (`sort: "publication_date"`) to test whether newer studies already addressed the gap.
4. **Synthesize defensible research gaps**: Classify each gap using a standard academic typology:
   - **Empirical / Population Gap** (understudied cohorts, regions, or domains)
   - **Methodological Gap** (over-reliance on cross-sectional/self-report/small-N designs)
   - **Theoretical / Conceptual Gap** (untested mechanisms or fragmented constructs)
   - **Evidence-Conflict / Contradiction Gap** (divergent findings across `accepted_papers`)
   - **Temporal / Contextual Gap** (outdated evidence base before recent technological/policy shifts)
5. **Anchor every gap to citations**: Link every proposed gap directly to at least two specific `accepted_papers` entries (`Author (Year)`, `DOI`, and observed `limitations` or `claims`) plus any relevant `open_questions`.
6. **Persist refined questions**: Append validated gap questions to `open_questions` in `thesis-memory.json` via `thesis_memory_manage` (`action: "meta"`).
7. **Pre-finalization check**: Read `references/quality-check.md` before finalizing output.

## 3. Tool Execution

### Primary (MCP)

Mode A — Pilot search and memory initialization:

```json
{
  "tool": "research_search",
  "arguments": {
    "query": "(\"cognitive load\" OR \"working memory\") AND (\"large language models\" OR \"AI tutors\")",
    "sources": ["openalex", "arxiv"],
    "year_from": 2020,
    "per_page": 10,
    "sort": "cited_by_count"
  }
}
```

```json
{
  "tool": "thesis_memory_manage",
  "arguments": {
    "action": "init",
    "path": "thesis-memory.json",
    "topic": "<refined thesis topic>"
  }
}
```

Mode B — Status check, forward snowball check, and storing gap questions:

```json
{
  "tool": "thesis_memory_manage",
  "arguments": {
    "action": "status",
    "path": "thesis-memory.json"
  }
}
```

```json
{
  "tool": "research_expand",
  "arguments": {
    "dois": ["10.xxxx/seed1", "10.xxxx/seed2"],
    "direction": "forward",
    "per_page": 15,
    "year_from": 2023
  }
}
```

```json
{
  "tool": "thesis_memory_manage",
  "arguments": {
    "action": "meta",
    "path": "thesis-memory.json",
    "keywords": ["cognitive load", "AI tutoring"],
    "open_questions": ["Gap 1: Lack of longitudinal RCTs measuring retention beyond 4 weeks..."]
  }
}
```

### Fallback (CLI)

```bash
# Mode A: Run pilot search and initialize thesis memory
python3 -m researchpilot search "(cognitive load OR working memory) AND (AI tutors)" --sources openalex,arxiv --year-from 2020 --per-page 10
python3 -m researchpilot memory init thesis-memory.json --topic "Refined thesis topic"

# Mode B: Inspect memory status and forward-expand key accepted DOIs to test gap novelty
python3 -m researchpilot memory status thesis-memory.json
python3 -m researchpilot expand 10.xxxx/seed1 10.xxxx/seed2 --direction forward --year-from 2023 --per-page 15

# Save discovered keywords and gap questions into thesis-memory.json
python3 -m researchpilot memory meta thesis-memory.json --keyword "cognitive load" --question "Gap 1: ..."
```

## 4. Anti-Hallucination & Safety Gates

- **Never claim a gap is "unexplored" without checking**: In Mode B, check `research_expand(direction="forward")` or `research_search` before declaring a topic completely absent; frame claims accurately as *"within the screened corpus (`accepted_papers`) and targeted forward search up to [date/query], no study addressed..."*.
- **No ungrounded gaps**: Every Mode B gap MUST cite exact papers (`Author`, `Year`, `DOI`) and their recorded `limitations`/`claims` from `thesis-memory.json`.
- **Never fabricate search hit counts or DOIs**: Report only actual counts/papers returned by `research_search` or `research_expand`.
- **Respect `maybe_papers`**: If relevant papers sit unscreened in `maybe_papers`, flag them as potential gap-closers requiring `paper-deep-read` before finalizing the gap claim.

## 5. Output Contract

- **Mode A Output**:
  1. Selected Framework (`PICO`, `SPIDER`, or `PCC`) breakdown table.
  2. Candidate Research Questions (1 primary + 2 sub-questions).
  3. Reproducible Boolean Queries + Inclusion/Exclusion Criteria.
  4. Pilot `research_search` Signal (real hit count / sample titles, or marked `search_not_run` if offline).
- **Mode B Output**:
  1. Corpus Coverage Summary (`accepted_papers`, `maybe_papers`, `open_questions` counts).
  2. Gap Synthesis Matrix (`Gap ID` | `Gap Type` | `Evidence & Limitations Cited (Author, Year, DOI)` | `Novelty Check (Forward Search)` | `Candidate Thesis RQ`).
  3. Recommended Next Step (`thesis_memory_manage` `meta` update + candidate study design).

## 6. Pre-Finalization Check

Before delivering the framing or gap report, read `references/quality-check.md` and confirm every rule is satisfied.
