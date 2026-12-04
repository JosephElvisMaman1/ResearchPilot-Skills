---
name: citation-audit
description: Audit and validate DOIs, citation metadata, retractions, and citation risk levels (low, moderate, high, unknown) via CrossRef and Semantic Scholar, and update thesis-memory.json. Use for English or Spanish academic intents such as "citation audit", "validate DOIs", "check retractions", "verify references", "audit draft citations", "auditoría de citas", "validar DOIs", "verificar referencias", or "detectar artículos retractados".
---

# Citation Audit

Rigorous bibliographic verification, retraction screening, citation-risk stratification, and draft-to-memory alignment auditing.

## 1. Purpose & When to Use

Use this skill before citing papers in a thesis chapter or when reviewing an existing reference list or draft manuscript:

- Batch-validating DOIs from `accepted_papers`, `maybe_papers`, or a bibliography list via **CrossRef** (and optionally **Semantic Scholar** for `influential_citations`).
- Detecting **retracted** papers (`retracted: true`) so they are immediately marked `reject` and excluded from citations.
- Stratifying citation reliability into `low`, `moderate`, `high`, or `unknown` risk levels.
- Auditing draft manuscript text (Markdown, LaTeX, or plain text) to catch untracked citations, rejected papers, or unverified DOIs.
- Updating `thesis-memory.json` decisions and audit notes.

## 2. Step-by-step Methodological Workflow

1. **Collect Target References or Draft Text**:
   - From `thesis-memory.json`: inspect `accepted_papers` and `maybe_papers` via `thesis_memory_manage` (`action: "status"` or reading the memory file) to gather DOIs requiring validation.
   - From a draft manuscript: ask the user for confirmation before sending private manuscript text if any external verification is triggered, or run local memory alignment first.
2. **Run DOI Validation (Batch or Single)**:
   - Call `research_validate` with `doi` or `dois` and `semantic: true` when influential citation counts are needed to distinguish well-established evidence from uncited or anomalous works.
   - Inspect `crossref_metadata` (`retracted`, `publisher`, `journal`, `license`, `influential_citations`) and `citation_context` (`risk_level`, `recommended_use`).
3. **Run Draft Audit (When Auditing Manuscript Text)**:
   - Call `research_audit_draft` with `text`, `memory_path: "thesis-memory.json"`, `verify_online: true`, and `semantic: true` (when helpful) to cross-check extracted DOIs and parenthetical `(Author, Year)` citations against thesis memory and CrossRef.
4. **Apply Retraction & Risk Stratification Rules**:
   - **Retracted (`retracted: true`)**: Immediate `decision: "reject"`, risk `high`, `recommended_use: "do not cite — retracted"`. Update `thesis-memory.json` immediately and warn the user never to cite it.
   - **`low` risk**: Not retracted, strong citation base (`cited_by_count >= 20` or `influential_citations >= 5`). Safe to cite as established evidence/background once claims are verified against the paper.
   - **`moderate` risk**: Not retracted, modest citation footprint (`5 <= cited_by_count < 20` or `1–4` citations). Verify methodology and primary claims carefully before relying on it for core arguments.
   - **`high` risk** (non-retracted): Zero citations after > 3 years since publication, or marked rejected in memory. Do not rely on as primary support without independent corroboration.
   - **`unknown` risk**: Missing citation count metadata or very recent publication (`<= 2` years old with 0 citations). Preserve uncertainty (`verify before citing`); do not label as low risk.
5. **Update Thesis Memory**:
   - Persist status updates via `thesis_memory_manage` (`action: "decide"`):
     - Set `decision: "reject"` and `notes: "retracted — do not cite"` for any retracted work.
     - Keep valid `low`/`moderate` papers in `keep` (or promote from `maybe` once relevance is confirmed) and annotate `notes` with risk level and CrossRef/Semantic Scholar observations.
6. **Pre-Finalization Quality Check**:
   - Before outputting the audit report, read `references/quality-check.md` and verify all checks.

## 3. Tool Execution

### Primary (MCP)

Use the `researchpilot` MCP server tools:

1. **Batch or single DOI validation**:
   - `research_validate`:
     - `dois: ["10.xxxx/xxxx", "10.yyyy/yyyy"]` (or `doi: "10.xxxx/xxxx"`)
     - `semantic: true`
     - `email: "<polite-pool email>"` (optional; overrides `RESEARCHPILOT_EMAIL`)
2. **Draft citation & memory alignment audit**:
   - `research_audit_draft`:
     - `text: "<draft text>"`
     - `memory_path: "thesis-memory.json"`
     - `verify_online: true`
     - `semantic: true`
3. **Update thesis memory decisions**:
   - `thesis_memory_manage`:
     - `action: "decide"`, `path: "thesis-memory.json"`, `identifier: "<DOI>"`, `decision: "reject"`, `notes: "retracted — do not cite"`
     - `action: "status"`, `path: "thesis-memory.json"`

### Fallback (CLI)

If MCP tools are unavailable, run the `researchpilot` Python CLI directly:

```bash
# 1. Validate a single DOI via CrossRef + Semantic Scholar
python3 -m researchpilot validate "10.xxxx/xxxxx" --semantic

# 2. Batch-validate an evidence-card JSON file (and optionally enrich OA URLs)
python3 -m researchpilot validate --from-json search_results.json --semantic > validated_results.json

# 3. Audit a draft file against thesis-memory.json and CrossRef online
python3 -m researchpilot audit draft.md --memory thesis-memory.json --verify-online --semantic > audit_report.json

# 4. Immediately reject any retracted paper in thesis memory
python3 -m researchpilot memory decide thesis-memory.json "10.xxxx/retracted-doi" --decision reject --notes "retracted — do not cite"

# 5. Inspect updated memory counts
python3 -m researchpilot memory status thesis-memory.json
```

## 4. Anti-Hallucination & Safety Gates

- **Never fabricate DOIs or validation statuses**: Never guess whether a DOI is valid, peer-reviewed, or non-retracted. If CrossRef lookup fails or returns an error, report `verified: false` and `risk_level: "unknown"`.
- **Strict retraction enforcement**: Any paper with `crossref_metadata.retracted == true` MUST be flagged as high severity, marked `decision: "reject"` in `thesis-memory.json`, and accompanied by an explicit **"do not cite"** warning.
- **No conflation of citation counts with claim truth**: CrossRef `is-referenced-by-count` and Semantic Scholar `influentialCitationCount` measure citation volume/influence, not whether citing papers support or contradict the claims. State this limitation clearly; if supporting vs. contrasting context is needed, note that manual inspection or Scite context review is required.
- **Preserve uncertainty**: Papers without DOIs (e.g., certain arXiv preprints or grey literature) cannot be validated via CrossRef DOI lookup; mark them `unknown` risk and flag for manual verification.
- **Privacy gate**: Before sending private, unpublished thesis draft text to any external API or third-party service, ask the user for explicit confirmation. Note that `research_audit_draft` extracts DOIs locally and only queries CrossRef/Semantic Scholar with those DOIs when `verify_online: true`, whereas sending full draft text externally requires explicit user approval.

## 5. Output Contract

Return structured validation results matching `schemas/crossref-validate.schema.json` (or batch summary + draft audit flags) and updated `schemas/thesis-memory.schema.json` state:

```json
{
  "platform": "CrossRef",
  "results": [
    {
      "platform": "CrossRef",
      "paper": {
        "title": "Exact CrossRef title",
        "authors": ["..."],
        "year": 2022,
        "doi": "10.xxxx/xxxxx",
        "url": "https://doi.org/10.xxxx/xxxxx",
        "citation_status": {
          "counts_available": true,
          "supporting": null,
          "contrasting": null,
          "mentioning": 42
        },
        "decision": "keep | maybe | reject",
        "notes": "retracted — do not cite | validated low-risk"
      },
      "crossref_metadata": {
        "publisher": "Publisher Name",
        "journal": "Journal Name",
        "license": "https://...",
        "retracted": false,
        "influential_citations": 6
      },
      "citation_context": {
        "risk_level": "low | moderate | high | unknown",
        "recommended_use": "cite as background | verify before citing | do not cite — retracted",
        "note": "Explanation of risk classification"
      }
    }
  ],
  "retracted_dois": [],
  "errors": [],
  "memory_updated": true
}
```

## 6. Pre-Finalization Check

Before delivering the final output, read `references/quality-check.md` and confirm every item passes.
