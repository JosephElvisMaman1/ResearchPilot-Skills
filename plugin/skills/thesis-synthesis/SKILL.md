---
name: thesis-synthesis
description: Draft and synthesize academic thesis prose strictly grounded in accepted_papers from thesis-memory.json, emit an explicit claim-to-source verification map (supported or needs_verification), reject unsupported claims, audit the resulting draft, and optionally export verified bibliographies. Use for English or Spanish academic writing intents such as "thesis synthesis", "draft literature review", "write background section", "synthesize accepted papers", "export bibliography", "redacción de tesis", "síntesis de literatura", "redactar marco teórico", or "exportar bibliografía".
---

# Thesis Synthesis

Evidence-grounded academic synthesis and section drafting anchored exclusively in validated `accepted_papers` from `thesis-memory.json`, paired with a mandatory claim-level `source_map` and post-draft citation audit.

## 1. Purpose & When to Use

Use this skill when moving from screened and audited evidence to structured thesis writing:

- Synthesizing findings, methods, agreements, contradictions, and research gaps across `accepted_papers` in `thesis-memory.json` for a target section (`background`, `literature review`, `methods`, `results`, `discussion`, or `conclusion`).
- Producing academic prose accompanied by an explicit `source_map` mapping every factual/empirical claim to exact DOIs/titles (`supported` vs. `needs_verification`), while **rejecting any claim not backed by an accepted paper**.
- Running an automated alignment and retraction check (`research_audit_draft`) on the drafted text against `thesis-memory.json`.
- Exporting an accepted-only bibliography (`bibtex`, `markdown`, `ris`, or `matrix`) via `thesis_export`.

Do **not** use `maybe_papers` or `rejected_papers` as citation backing in final prose. If essential evidence is still sitting in `maybe_papers`, route it through `literature-review` screening and `citation-audit` first.

## 2. Step-by-step Methodological Workflow

1. **Inspect Accepted Evidence in Thesis Memory**:
   - Verify `thesis-memory.json` status via `thesis_memory_manage` (`action: "status"`) and read `accepted_papers` (plus `open_questions` for gap discussion).
   - Confirm that every paper to be cited has `decision: "keep"` in `accepted_papers`, is not marked retracted, and has verified metadata (`title`, `authors`, `year`, `doi` or `url`).
   - If `accepted_papers` is empty or lacks sufficient verified DOIs, stop and instruct the user to run `literature-review` + `citation-audit` first rather than drafting from memory or general knowledge.
2. **Build an Evidence Matrix Before Writing**:
   - Group `accepted_papers` by theme, method, finding, and limitation.
   - Only extract `claims`, `methods`, and `limitations` explicitly present in the stored `accepted_papers` records (abstracts, notes, or user-supplied full-text excerpts).
3. **Draft Section Prose Strictly Grounded in `accepted_papers`**:
   - Write clear, formal academic prose for the requested section (`background`, `literature review`, `methods`, `results`, `discussion`, or `conclusion`) synthesizing across multiple studies rather than listing isolated summaries.
   - Cite sources consistently using `(Author, Year)` and/or DOI references matching `accepted_papers`.
   - **Strict Rejection Rule**: Reject (omit or refuse to assert as fact) any empirical claim, statistic, quote, or causal link that is not directly backed by an accepted paper in `thesis-memory.json`. If a structural transition or conceptual gap requires further evidence, record it in `gaps` and `open_questions` instead of fabricating a citation.
4. **Construct Explicit `source_map`**:
   - Decompose every substantive claim in the draft into an entry:
     - `claim`: concise statement from the drafted prose
     - `sources`: list of backing DOI(s) and exact title(s) from `accepted_papers`
     - `status`: `"supported"` (directly backed by verified accepted paper metadata/claims/abstract) or `"needs_verification"` (only abstract-level support, partial match, or pending full-text page check—never present `"needs_verification"` as settled fact without flagging it)
   - Any candidate claim with zero accepted-paper backing must be rejected from the draft (never shipped as `"supported"`).
5. **Audit the Generated Draft**:
   - Run `research_audit_draft` on the drafted prose with `memory_path: "thesis-memory.json"` (and `verify_online: true` after user confirmation if online re-verification is desired) to verify zero `rejected_in_memory`, zero `untracked_in_memory`, and zero `retracted_doi` flags.
6. **Optional Bibliography Export**:
   - When the user requests a bibliography or synthesis table, call `thesis_export` with `input_path: "thesis-memory.json"`, `only_accepted: true`, and `format: "bibtex" | "markdown" | "ris" | "matrix"`.
7. **Pre-Finalization Quality Check**:
   - Before delivering the draft and `source_map`, read `references/quality-check.md` and verify every gate.

## 3. Tool Execution

### Primary (MCP)

Use the `researchpilot` MCP server tools:

1. **Check thesis memory state**:
   - `thesis_memory_manage`:
     - `action: "status"`, `path: "thesis-memory.json"`
2. **Audit drafted prose against `thesis-memory.json`**:
   - `research_audit_draft`:
     - `text: "<drafted section prose>"`
     - `memory_path: "thesis-memory.json"`
     - `verify_online: false` (set `true` with user consent to re-verify DOIs via CrossRef)
     - `semantic: false`
3. **Optional bibliography / matrix export (accepted papers only)**:
   - `thesis_export`:
     - `input_path: "thesis-memory.json"`
     - `format: "bibtex"` (`"bibtex"` | `"markdown"` | `"ris"` | `"matrix"`)
     - `only_accepted: true`
4. **Optional memory note updates (e.g., new open questions identified during synthesis)**:
   - `thesis_memory_manage`:
     - `action: "meta"`, `path: "thesis-memory.json"`, `open_questions: [...]`

### Fallback (CLI)

If MCP tools are unavailable, run the `researchpilot` Python CLI directly:

```bash
# 1. Inspect accepted/maybe/rejected counts in thesis memory
python3 -m researchpilot memory status thesis-memory.json

# 2. Audit drafted prose against thesis-memory.json (add --verify-online --semantic if approved)
python3 -m researchpilot audit draft_section.md --memory thesis-memory.json

# 3. Export accepted-only bibliography in BibTeX, Markdown, RIS, or Matrix format
python3 -m researchpilot export thesis-memory.json --format bibtex --only-accepted --output references.bib
python3 -m researchpilot export thesis-memory.json --format matrix --only-accepted --output synthesis_matrix.md

# 4. Record newly identified synthesis gaps as open questions
python3 -m researchpilot memory meta thesis-memory.json --question "<evidence gap identified during drafting>"
```

## 4. Anti-Hallucination & Safety Gates

- **Accepted-Papers-Only Grounding**: Every cited claim MUST trace to at least one entry in `thesis-memory.json` -> `accepted_papers`. Reject any claim lacking accepted-paper support—never fill gaps with unverified training-data citations.
- **No Fabricated Quotes, Metrics, or DOIs**: Never invent direct quotations, p-values, sample sizes, percentages, page numbers, or DOIs. If an accepted paper only has an abstract in `thesis-memory.json` and lacks full-text details, mark claims relying on finer methodological details as `needs_verification` and note the limitation.
- **Zero Tolerance for Retracted or Rejected Citations**: Never cite any paper in `rejected_papers` or flagged `retracted: true`. Confirm `research_audit_draft` reports `retracted_count == 0` and zero `rejected_in_memory` / `untracked_in_memory` flags.
- **Preserve Uncertainty**: Distinguish clearly between `supported` claims and `needs_verification` claims in `source_map`. Highlight conflicting findings and evidence gaps in `gaps`.
- **Privacy Gate**: Ask the user for explicit confirmation before sending private thesis draft text, unpublished results, or confidential notes to any external service (including enabling `verify_online: true` or external drafting APIs if any). Local `research_audit_draft` with `verify_online: false` runs entirely offline against `thesis-memory.json`.

## 5. Output Contract

Return both the drafted academic prose and an explicit `source_map` (compatible with `schemas/jenni-draft.schema.json` and `schemas/thesis-memory.schema.json`), plus audit results and optional exported bibliography reference:

```json
{
  "section": "literature review",
  "draft": "Academic prose grounded strictly in accepted_papers with explicit citations...",
  "source_map": [
    {
      "claim": "Specific empirical or conceptual claim stated in the draft.",
      "sources": [
        "10.xxxx/accepted1 — Exact Paper Title (Author, 2022)"
      ],
      "status": "supported"
    },
    {
      "claim": "Claim backed only at abstract level pending full-text verification.",
      "sources": [
        "10.xxxx/accepted2 — Exact Paper Title (Author, 2023)"
      ],
      "status": "needs_verification"
    }
  ],
  "rejected_claims": [
    "Any proposed claim excluded because no paper in accepted_papers supported it."
  ],
  "gaps": [
    "Explicit evidence gaps or open_questions requiring additional literature search."
  ],
  "draft_audit": {
    "retracted_count": 0,
    "high_risk_count": 0,
    "untracked_count": 0,
    "flags": []
  },
  "bibliography_export": {
    "format": "bibtex | markdown | ris | matrix | null",
    "only_accepted": true,
    "output_path": "references.bib"
  }
}
```

Note on schema interoperability: when exporting to downstream tools expecting `schemas/jenni-draft.schema.json`, map `needs_verification` entries to `partial` (when partially backed by abstract/metadata) and never emit `unsupported` claims inside final accepted prose.

## 6. Pre-Finalization Check

Before delivering the final output, read `references/quality-check.md` and confirm every item passes.
