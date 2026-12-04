---
name: literature-review
description: Conduct systematic multi-source academic literature searches across OpenAlex and arXiv, apply PICO/SPIDER inclusion and exclusion criteria, screen papers into keep/maybe/reject, and persist results to thesis-memory.json. Use for English or Spanish thesis/research requests such as "literature review", "systematic search", "find papers", "screen studies", "revisión de literatura", "búsqueda bibliográfica", "estado del arte", or "criterios de inclusión y exclusión".
---

# Literature Review

Systematic, multi-source literature discovery, structured eligibility screening, and persistent session-memory tracking for thesis and academic research workflows.

## 1. Purpose & When to Use

Use this skill at the start of a research phase or whenever expanding the evidence base for a new sub-question:

- Formulating structured search queries using **PICO** (Population, Intervention, Comparison, Outcome) or **SPIDER** (Sample, Phenomenon of Interest, Design, Evaluation, Research type).
- Running federated academic searches across **OpenAlex** and **arXiv** with automatic deduplication.
- Screening candidate papers against explicit inclusion/exclusion criteria into `keep`, `maybe`, or `reject`.
- Initializing and updating `thesis-memory.json` (`accepted_papers`, `maybe_papers`, `rejected_papers`, `useful_keywords`, `authors_to_watch`, `open_questions`).

If you already have seed DOIs and want forward/backward citation traversal, use `citation-snowballing`. If you need to verify DOIs and retraction risk for screened papers, follow up with `citation-audit`.

## 2. Step-by-step Methodological Workflow

1. **Frame the Research Question (PICO / SPIDER)**:
   - For empirical/intervention questions, decompose into **PICO** (`Population`, `Intervention`, `Comparison`, `Outcome`).
   - For qualitative, mixed-methods, or computing/design questions, decompose into **SPIDER** (`Sample`, `Phenomenon of Interest`, `Design`, `Evaluation`, `Research type`).
   - Translate non-English concepts into 3–5 focused English query terms (preserving domain-specific Spanish or local terms as secondary queries if regional literature is required).
2. **Define Explicit Inclusion & Exclusion Criteria**:
   - Record date range (`year_from`), study types, methodological requirements, language scope, and out-of-scope topics before screening.
3. **Initialize or Inspect Thesis Memory**:
   - Check whether `thesis-memory.json` already exists via `thesis_memory_manage` (`action: "status"`). If not, create it with `action: "init"` and the research `topic`.
4. **Execute Multi-Source Search**:
   - Run `research_search` across `["openalex", "arxiv"]` (or run iterative sub-queries for distinct PICO/SPIDER facets).
   - Inspect `gaps` in the response in case one source failed or returned zero results; broaden terms or adjust `year_from` if needed.
   - Optionally call `research_open_access` on promising DOIs to check whether legal full-text PDFs are available before making a final `keep` decision.
5. **Screen & Persist Candidates (`keep` / `maybe` / `reject`)**:
   - Add deduplicated candidate papers into `thesis-memory.json` (`thesis_memory_manage` with `action: "add"` — newly added papers default to `maybe_papers` unless already tagged).
   - Evaluate titles, abstracts, and metadata against the inclusion/exclusion criteria.
   - Update each paper's screening decision using `thesis_memory_manage` (`action: "decide"`):
     - `keep` -> moves to `accepted_papers` (must still undergo `citation-audit` before being cited in a draft).
     - `maybe` -> remains in `maybe_papers` for full-text check or secondary review. **Never discard `maybe` papers.**
     - `reject` -> moves to `rejected_papers` with a brief exclusion reason in `notes`.
6. **Capture Search Metadata**:
   - Persist effective search strings, recurring authors, and unresolved gaps via `thesis_memory_manage` (`action: "meta"`) with `keywords`, `authors`, and `open_questions`.
7. **Pre-Finalization Quality Check**:
   - Before presenting the final review summary, read `references/quality-check.md` and verify every gate.

## 3. Tool Execution

### Primary (MCP)

Use the `researchpilot` MCP server tools:

1. **Initialize or inspect memory**:
   - `thesis_memory_manage`:
     - `action: "init"`, `path: "thesis-memory.json"`, `topic: "<research topic>"`
     - `action: "status"`, `path: "thesis-memory.json"`
2. **Search OpenAlex + arXiv**:
   - `research_search`:
     - `query: "<3-5 focused search terms>"`
     - `sources: ["openalex", "arxiv"]`
     - `year_from: 2015`, `per_page: 20`, `sort: "cited_by_count"` (or `"publication_date"` for recent preprints)
     - `open_access: false` (set `true` if restricting to OA works)
3. **Optional Open-Access PDF check**:
   - `research_open_access`:
     - `doi: "<candidate DOI>"`, `email: "<polite-pool email>"`
4. **Persist papers, screening decisions, and search metadata**:
   - `thesis_memory_manage`:
     - `action: "add"`, `path: "thesis-memory.json"`, `papers: [...]`
     - `action: "decide"`, `path: "thesis-memory.json"`, `identifier: "<DOI or exact title>"`, `decision: "keep" | "maybe" | "reject"`, `notes: "<inclusion/exclusion rationale>"`
     - `action: "meta"`, `path: "thesis-memory.json"`, `keywords: [...]`, `authors: [...]`, `open_questions: [...]`

### Fallback (CLI)

If MCP tools are unavailable, run the `researchpilot` Python CLI directly:

```bash
# 1. Initialize thesis memory (skip if file already exists)
python3 -m researchpilot memory init thesis-memory.json --topic "<research topic>"

# 2. Run federated search across OpenAlex and arXiv and save JSON
python3 -m researchpilot search "<query>" --sources openalex,arxiv --year-from 2015 --per-page 20 --sort cited_by_count > search_results.json

# 3. Add deduplicated candidates to thesis memory
python3 -m researchpilot memory add thesis-memory.json search_results.json

# 4. Record screening decisions (keep | maybe | reject)
python3 -m researchpilot memory decide thesis-memory.json "<doi_or_title>" --decision keep --notes "Meets PICO criteria; empirical evaluation"
python3 -m researchpilot memory decide thesis-memory.json "<doi_or_title>" --decision reject --notes "Excluded: wrong population / non-empirical commentary"

# 5. Record keywords, authors to watch, and open questions
python3 -m researchpilot memory meta thesis-memory.json --keyword "<term>" --author "<author>" --question "<open question>"

# 6. Check current screening counts
python3 -m researchpilot memory status thesis-memory.json
```

## 4. Anti-Hallucination & Safety Gates

- **Never fabricate bibliographic data**: Never invent paper titles, authors, years, DOIs, URLs, abstracts, or citation counts. Only report values returned by `research_search` or `research_open_access`.
- **Do not treat abstracts as full text**: If only title/abstract metadata was returned, explicitly state that screening was based on title/abstract and mark uncertain papers `maybe` pending full-text review.
- **No silent drops**: Every retrieved paper selected for tracking must be routed to `accepted_papers` (`keep`), `maybe_papers` (`maybe`), or `rejected_papers` (`reject`). Never silently omit `maybe` candidates.
- **Preserve uncertainty & source gaps**: If OpenAlex or arXiv fails, times out, or returns zero hits, report the exact `gaps` message rather than implying comprehensive coverage.
- **Audit gate before citing**: Explicitly note that `keep` papers must pass `citation-audit` (`research_validate`) before being cited in thesis prose.
- **Offline / Plan-only transparency**: If neither MCP nor CLI network access is available, clearly label the output as a **search plan** (queries, PICO/SPIDER table, criteria) and never claim live databases were queried.
- **Privacy gate**: Ask the user before transmitting private, unpublished manuscript text, proprietary datasets, or confidential institutional notes to external services. (Standard keyword queries to public search APIs do not contain private text, but confirm if the user supplies sensitive project titles or draft excerpts.)

## 5. Output Contract

Return a structured summary aligned with `schemas/openalex-search.schema.json`, `schemas/paper.schema.json`, and `schemas/thesis-memory.schema.json`:

```json
{
  "query": "focused search query",
  "framework": "PICO | SPIDER",
  "inclusion_criteria": ["..."],
  "exclusion_criteria": ["..."],
  "sources_succeeded": ["openalex", "arxiv"],
  "total_results": 0,
  "papers": [
    {
      "title": "Exact returned title",
      "authors": ["Author A", "Author B"],
      "year": 2023,
      "doi": "10.xxxx/xxxxx",
      "url": "https://...",
      "abstract": "Reconstructed or returned abstract, or null",
      "claims": [],
      "methods": [],
      "limitations": [],
      "decision": "keep | maybe | reject",
      "notes": "Screening rationale tied to inclusion/exclusion criteria"
    }
  ],
  "memory_summary": {
    "path": "thesis-memory.json",
    "accepted_papers": 0,
    "maybe_papers": 0,
    "rejected_papers": 0
  },
  "gaps": [],
  "next_step": "Run citation-audit on accepted_papers DOIs before drafting."
}
```

## 6. Pre-Finalization Check

Before delivering the final output, read `references/quality-check.md` and confirm every item passes.
