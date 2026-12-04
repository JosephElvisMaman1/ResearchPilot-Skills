---
name: claim-verifier
description: "Anti-hallucination citation and claim-alignment auditor for academic drafts (Markdown, LaTeX, or plain text). Use when the user asks to verify claims, audit citations, check for fabricated or retracted DOIs, detect references from rejected_papers or untracked sources, or confirm whether cited abstracts support draft statements (verificar citas, auditar borrador, detectar DOIs falsos o retractados, comprobar respaldo de afirmaciones)."
---

# Claim Verifier

Audit existing thesis chapters, literature reviews, or manuscript drafts against CrossRef metadata, Semantic Scholar citation signals, and `thesis-memory.json` to catch hallucinated DOIs, retracted papers, rejected-bucket citations, untracked references, and unsupported claims.

## 1. Purpose & When to Use

Use `claim-verifier` whenever a draft already contains citations or factual claims attributed to literature and needs verification before submission or advisor review:

- Checking whether every DOI in a Markdown, LaTeX, or plain-text draft resolves online and is not retracted.
- Ensuring citations in the draft do not point to `rejected_papers` in `thesis-memory.json` and flagging untracked `(Author, Year)` references.
- Auditing whether each paper's `abstract`, `claims`, and `limitations` actually support the surrounding claim in the draft (catching overclaiming, misattribution, or causal leaps).
- Producing a pre-submission citation integrity report (English or Spanish manuscripts).

## 2. Step-by-Step Methodological Workflow

1. **Collect inputs**: Obtain the draft text (`.md`, `.tex`, `.txt`, or pasted excerpt) and locate `thesis-memory.json` if one exists in the workspace.
2. **Run automated citation & DOI audit**: Execute `research_audit_draft` with `verify_online: true` and `memory_path` (add `semantic: true` when influential citation context is needed).
3. **Inspect structural & integrity flags** returned in `flags`, `doi_checks`, and `citation_checks`:
   - `retracted_doi` (`high`): Flag for immediate removal or replacement; never retain a retracted study as supporting evidence.
   - `doi_verification_failed` (`warning`): Treat unresolved or nonexistent DOIs as potentially hallucinated until manually confirmed via `research_search` or publisher record.
   - `rejected_in_memory` (`high`): Citation matches a paper explicitly marked `reject` in `rejected_papers`. Verify whether the exclusion reason invalidates the claim.
   - `untracked_in_memory` (`warning`): Citation is absent from `accepted_papers`, `maybe_papers`, and `rejected_papers`. Resolve it via `research_search` / `research_validate` before keeping it.
   - `high_risk_doi` (`high`): Low/zero citations after >3 years or elevated citation risk; inspect before relying on it for core claims.
4. **Check LaTeX / bibliography keys (if applicable)**: Because `research_audit_draft` extracts DOIs and parenthetical `(Author, Year)` patterns, if the draft is LaTeX using `\cite{key}` or `\parencite{key}`, also inspect the accompanying `.bib` file or reference list to map keys to DOIs/authors and verify them.
5. **Audit claim-to-evidence alignment**: For each cited sentence or paragraph in the draft:
   - Retrieve the matched paper's `abstract`, `claims`, `methods`, and `limitations` from `thesis-memory.json` (or fetch metadata via `research_search` / `research_validate` if untracked).
   - Compare the draft's exact assertion (direction of effect, population, mechanism, causal vs. correlational framing) against what is visible in the source abstract or verified notes.
   - Classify each claim-citation pair as `verified_supported`, `overclaimed_or_nuance_missing`, `unsupported_or_contradicted`, or `unverified` (when no abstract/full text is accessible).
6. **Optional memory hygiene**: If the user approves adding legitimate untracked papers found during verification, record them into `thesis-memory.json` (`maybe_papers`) using `thesis_memory_manage` (`action: "add"`), then screen (`keep`, `maybe`, `reject`).
7. **Pre-finalization check**: Read `references/quality-check.md` and validate every output section against its rules before delivering the audit report.

## 3. Tool Execution

### Primary (MCP)

Run the draft audit first:

```json
{
  "tool": "research_audit_draft",
  "arguments": {
    "text": "<full draft text or section excerpt>",
    "memory_path": "thesis-memory.json",
    "verify_online": true,
    "semantic": true,
    "use_cache": true
  }
}
```

If `untracked_in_memory` citations or missing abstracts need metadata lookup:

```json
{
  "tool": "research_validate",
  "arguments": {
    "dois": ["10.xxxx/example1", "10.xxxx/example2"],
    "semantic": true,
    "use_cache": true
  }
}
```

```json
{
  "tool": "research_search",
  "arguments": {
    "query": "<author surname + title keywords>",
    "sources": ["openalex", "arxiv"],
    "per_page": 5
  }
}
```

To inspect memory state or add newly surfaced papers as `maybe`:

```json
{
  "tool": "thesis_memory_manage",
  "arguments": {
    "action": "status",
    "path": "thesis-memory.json"
  }
}
```

### Fallback (CLI)

```bash
# Audit a Markdown, LaTeX, or text draft against thesis-memory.json with online CrossRef + Semantic Scholar checks
python3 -m researchpilot audit draft.md --memory thesis-memory.json --verify-online --semantic

# Audit pasted text from stdin without a memory file
python3 -m researchpilot audit - --verify-online < draft_excerpt.txt

# Validate individual untracked DOIs discovered in the draft
python3 -m researchpilot validate 10.1016/j.ijheh.2020.113629 --semantic

# Look up an untracked (Author, Year) citation by title/author
python3 -m researchpilot search "Author Title Keywords" --sources openalex,arxiv --per-page 5
```

## 4. Anti-Hallucination & Safety Gates

- **Never fabricate DOIs, citation counts, or quotes**: Only report DOIs, titles, years, and counts returned verbatim by `research_audit_draft`, `research_validate`, `research_search`, or present in `thesis-memory.json`.
- **Distinguish verified vs. unverified claims**: A valid CrossRef DOI proves the publication exists; it does **not** prove the paper supports the draft's specific claim. Separate `metadata_verified` from `claim_aligned`, and label any claim lacking an accessible abstract or full text as `unverified` (`needs_verification`).
- **Preserve screening status**: Respect `keep`, `maybe`, and `reject` terminology; never silently promote a `rejected_papers` entry to accepted.
- **Private manuscript protection**: Never upload, paste, or transmit private draft text to unrequested external search endpoints. Only pass DOIs, author names, or short bibliographic queries to `research_validate` / `research_search`; `research_audit_draft` extracts identifiers locally and only sends DOIs to CrossRef/Semantic Scholar.

## 5. Output Contract

Return a structured Markdown report (plus an optional JSON block mirroring `research_audit_draft` summary counts) containing:

1. **Audit Summary** (counts from `summary`: `total_dois`, `total_author_year`, `retracted_count`, `high_risk_count`, `untracked_count`, plus `rejected_cited_count` and `claim_alignment_counts`).
2. **Critical Integrity Flags** (table of `severity`, `type`, `target`, `memory_status`, `online_status`, `remediation`).
3. **DOI & Citation Verification Table**:
   - `Citation / DOI` | `In Memory Status (keep/maybe/reject/untracked)` | `CrossRef Verified` | `Retracted` | `Risk Level` | `Matched Title`
4. **Claim-to-Evidence Alignment Table**:
   - `Draft Claim (Quote / Line)` | `Cited Source` | `Alignment Status` (`verified_supported` / `overclaimed_or_nuance_missing` / `unsupported_or_contradicted` / `unverified`) | `Evidence Basis (Abstract / Memory Notes)` | `Suggested Revision`
5. **Next Actions** (prioritized fixes: remove retracted DOIs, replace `rejected_papers` citations, verify untracked sources, soften unsupported causal wording).

## 6. Pre-Finalization Check

Before presenting the final audit report, read `references/quality-check.md` and confirm every verification rule has been satisfied.
