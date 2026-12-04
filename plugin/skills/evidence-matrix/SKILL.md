---
name: evidence-matrix
description: "Generate a comparative literature synthesis matrix and PRISMA-lite screening flow summary from thesis-memory.json or evidence-card JSON. Use when the user asks for an evidence matrix, synthesis table, PRISMA summary, comparison of accepted studies, or literature screening overview (matriz de evidencia, tabla comparativa de estudios, resumen PRISMA, síntesis de literatura, comparar artículos aceptados)."
---

# Evidence Matrix

Transform `thesis-memory.json` (or an evidence-card JSON) into a structured comparative evidence matrix and PRISMA-lite screening flow summary for thesis chapters and systematic literature reviews.

## 1. Purpose & When to Use

Use `evidence-matrix` when the user has screened papers in `thesis-memory.json` and wants to:

- Inspect screening totals (`Identified -> Deduplicated -> Accepted / Maybe / Rejected`).
- Export or synthesize a comparative table across `accepted_papers` (`only_accepted: true`) or across the full screening pool (`accepted_papers`, `maybe_papers`, and `rejected_papers`).
- Compare study designs, methods, samples/contexts, key claims, limitations, screening decisions (`keep`, `maybe`, `reject`), and DOIs side by side.
- Identify convergent findings, methodological diversity, and gaps across included studies.

## 2. Step-by-Step Methodological Workflow

1. **Locate and inspect session memory**: Call `thesis_memory_manage` with `action: "status"` on `thesis-memory.json` (and read the JSON file directly when extracting `abstract`, `notes`, `design`, or `sample` details not printed in the baseline table).
2. **Generate the canonical matrix export**: Call `thesis_export` with `format: "matrix"`, `input_path: "<thesis-memory.json>"`, and `only_accepted: true` (for final synthesis) or `only_accepted: false` (for full screening transparency).
3. **Compute & verify the PRISMA-lite screening flow**:
   - `Identified`: Total records identified (`screening_stats.identified` or paper count).
   - `Deduplicated (Unique)`: Unique records after DOI/title deduplication (`screening_stats.deduplicated` / `Unique` in matrix output).
   - `Accepted (keep)`: Records in `accepted_papers`.
   - `Maybe (maybe)`: Records in `maybe_papers` (pending full-text review — do not discard).
   - `Rejected (reject)`: Records in `rejected_papers`.
4. **Build the enriched comparative synthesis table**: Starting from the `thesis_export` matrix output (`Author (Year) | Title | Methods | Key Claims | Limitations | Decision | DOI`), expand or map the columns requested for thesis synthesis:
   - `Author (Year)`
   - `Design / Methods` (from `methods`, `abstract`, or `notes`)
   - `Sample / Context` (extracted strictly from `abstract` or `notes`; mark `Not reported in memory` if absent)
   - `Key Claims` (from `claims`)
   - `Limitations` (from `limitations`)
   - `Decision` (`keep`, `maybe`, or `reject`)
   - `DOI` (exact DOI or `—` if missing)
5. **Synthesize cross-study patterns**: Summarize thematic agreements, contrasting results, dominant methodologies, and recurring limitations across `accepted_papers` (noting any unresolved items in `maybe_papers`).
6. **Pre-finalization check**: Read `references/quality-check.md` before returning the matrix.

## 3. Tool Execution

### Primary (MCP)

Check memory counts and status:

```json
{
  "tool": "thesis_memory_manage",
  "arguments": {
    "action": "status",
    "path": "thesis-memory.json"
  }
}
```

Export the Markdown evidence matrix + PRISMA-lite summary (accepted papers only):

```json
{
  "tool": "thesis_export",
  "arguments": {
    "format": "matrix",
    "only_accepted": true,
    "input_path": "thesis-memory.json"
  }
}
```

Export the full screening matrix (all buckets: `accepted_papers`, `maybe_papers`, `rejected_papers`):

```json
{
  "tool": "thesis_export",
  "arguments": {
    "format": "matrix",
    "only_accepted": false,
    "input_path": "thesis-memory.json"
  }
}
```

### Fallback (CLI)

```bash
# Check screening counts in thesis-memory.json
python3 -m researchpilot memory status thesis-memory.json

# Export evidence matrix for accepted papers only
python3 -m researchpilot export thesis-memory.json --format matrix --only-accepted

# Export full screening matrix to a Markdown file
python3 -m researchpilot export thesis-memory.json --format matrix --output evidence-matrix.md
```

## 4. Anti-Hallucination & Safety Gates

- **Never invent counts or screening totals**: All PRISMA-lite numbers (`Identified`, `Unique`/`Deduplicated`, `Accepted`, `Maybe`, `Rejected`) must come directly from `thesis_memory_manage(status)` / `thesis_export(format="matrix")` or exact array lengths in `thesis-memory.json`.
- **Never fabricate study details**: If `methods`, `claims`, `limitations`, or `Sample / Context` are missing from a paper entry in `thesis-memory.json`, write `Not reported in memory` or `needs_verification` — never infer sample sizes or designs from the title alone.
- **Never fabricate DOIs**: Output the exact DOI stored in memory or `—` if absent.
- **Respect `maybe_papers`**: Clearly report pending `maybe` papers when summarizing screening completeness so reviewers know the corpus status accurately.
- **Preserve privacy**: `thesis-memory.json` stays local; do not send user screening notes or private annotations to external services.

## 5. Output Contract

Deliver a clean Markdown synthesis document with:

1. **PRISMA-Lite Screening Flow Summary**:
   - `Identified` -> `Deduplicated` -> `Accepted (keep)` / `Maybe (maybe)` / `Rejected (reject)`
   - Scope indicator (`only_accepted: true` vs. full pool).
2. **Comparative Evidence Matrix** (Markdown table):
   `| Author (Year) | Design / Methods | Sample / Context | Key Claims | Limitations | Decision | DOI |`
3. **Cross-Study Synthesis Highlights**:
   - Convergent themes (grounded in cited rows)
   - Methodological patterns & gaps
   - Pending verification items (e.g., `maybe_papers` count or missing `Sample / Context` / `limitations` fields).

## 6. Pre-Finalization Check

Before finalizing output, read `references/quality-check.md` and verify all matrix, count, and anti-hallucination checks pass.
