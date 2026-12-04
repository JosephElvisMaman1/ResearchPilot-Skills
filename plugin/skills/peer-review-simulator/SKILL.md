---
name: peer-review-simulator
description: "Simulate a strict Q1 journal reviewer (Reviewer #2) or thesis defense committee against a draft manuscript and thesis-memory.json. Runs research_audit_draft first to ground citation checks, then evaluates argument logic, unsupported claims, selection bias, missing recent literature, and methodological weaknesses, producing prioritized revisions and defense questions (simular revisión por pares, revisor 2, crítica de borrador, preguntas de defensa de tesis, evaluar manuscrito Q1)."
---

# Peer Review Simulator

Stress-test a thesis chapter or manuscript draft from the perspective of a rigorous Q1 journal referee ("Reviewer #2") and thesis defense committee, grounding every citation critique in `research_audit_draft` and `thesis-memory.json`.

## 1. Purpose & When to Use

Use `peer-review-simulator` before submitting a paper to a journal or sending a thesis chapter to an advisor/committee:

- Auditing a draft + `thesis-memory.json` for retracted, rejected, unverified, or cherry-picked citations.
- Identifying logical leaps, overclaimed causality, unaddressed counter-evidence, and methodological threats to validity.
- Checking whether recent literature citing the draft's core anchors is missing (`research_expand` / `research_search`).
- Generating a prioritized revision roadmap (`P0` / `P1` / `P2`) and realistic oral defense / Reviewer #2 questions with evidence-backed response strategies.

## 2. Step-by-Step Methodological Workflow

1. **Ground citation integrity first**: Run `research_audit_draft` on the draft text with `memory_path` (if `thesis-memory.json` exists), `verify_online: true`, and `semantic: true`.
   - Record all `retracted_doi`, `doi_verification_failed`, `rejected_in_memory`, `untracked_in_memory`, and `high_risk_doi` flags as non-negotiable review blockers.
2. **Audit corpus coverage & selection bias**: Inspect `thesis-memory.json` (`thesis_memory_manage` `status` + reading `accepted_papers`, `maybe_papers`, `rejected_papers`, `open_questions`):
   - Check whether the draft selectively cites favorable `accepted_papers` while ignoring limitations, contrasting findings, or unresolved `maybe_papers`.
   - Flag any cited `rejected_papers` or ignored high-relevance `accepted_papers`.
3. **Probe for missing recent literature**: Select 2–3 core anchor DOIs from the draft or `accepted_papers` and run `research_expand` (`direction: "forward"`, `year_from` set to recent years) or `research_search` (`sort: "publication_date"`). Only cite papers actually returned by these tools when pointing out missing recent studies.
4. **Evaluate the manuscript across five strict Q1 review axes**:
   - **Axis 1 — Citation & Evidence Grounding**: Retracted/invalid DOIs, untracked citations, claim-abstract mismatches.
   - **Axis 2 — Argument Logic & Claim Calibration**: Correlational evidence framed causally, vague constructs, unstated assumptions, missing boundary conditions.
   - **Axis 3 — Selection & Synthesis Bias**: One-sided framing, omission of null/contrasting results, synthesis limited to paper-by-paper summaries instead of analytical synthesis.
   - **Axis 4 — Literature Completeness**: Missing recent forward-cited works or foundational anchors verified via `research_expand` / `research_search`.
   - **Axis 5 — Methodological Rigor & Validity**: Sampling bias, measurement validity, confounders, missing baseline/comparison, reproducibility gaps.
5. **Synthesize Reviewer #2 Report & Defense Prep**:
   - Simulated Editorial / Committee Signal (`Major Revision`, `Minor Revision`, `Reject & Resubmit`, or `Defense Readiness: Conditional`).
   - Prioritized Revision Items (`P0 Blocker`, `P1 Major`, `P2 Minor`), each referencing exact draft quotes/sections.
   - 5–8 Likely Reviewer #2 / Defense Committee Questions paired with suggested response strategies grounded in `accepted_papers`.
6. **Pre-finalization check**: Read `references/quality-check.md` before delivering the review.

## 3. Tool Execution

### Primary (MCP)

Step 1 — Mandatory citation & memory audit:

```json
{
  "tool": "research_audit_draft",
  "arguments": {
    "text": "<full draft text>",
    "memory_path": "thesis-memory.json",
    "verify_online": true,
    "semantic": true,
    "use_cache": true
  }
}
```

Step 2 — Check screening corpus completeness:

```json
{
  "tool": "thesis_memory_manage",
  "arguments": {
    "action": "status",
    "path": "thesis-memory.json"
  }
}
```

Step 3 — Check for missing recent follow-up literature from anchor DOIs:

```json
{
  "tool": "research_expand",
  "arguments": {
    "dois": ["10.xxxx/anchor1", "10.xxxx/anchor2"],
    "direction": "forward",
    "per_page": 15,
    "year_from": 2023
  }
}
```

Optional targeted search for recent counter-evidence:

```json
{
  "tool": "research_search",
  "arguments": {
    "query": "<core construct AND (limitations OR replication OR meta-analysis)>",
    "sources": ["openalex", "arxiv"],
    "year_from": 2022,
    "per_page": 10,
    "sort": "publication_date"
  }
}
```

### Fallback (CLI)

```bash
# 1. Run draft audit against thesis-memory.json with CrossRef + Semantic Scholar checks
python3 -m researchpilot audit draft.md --memory thesis-memory.json --verify-online --semantic

# 2. Inspect thesis memory counts
python3 -m researchpilot memory status thesis-memory.json

# 3. Check forward citations for recent missing literature
python3 -m researchpilot expand 10.xxxx/anchor1 10.xxxx/anchor2 --direction forward --year-from 2023 --per-page 15

# 4. Search recent publications on counter-arguments or replications
python3 -m researchpilot search "construct AND (replication OR meta-analysis)" --sources openalex,arxiv --year-from 2022 --sort publication_date --per-page 10
```

## 4. Anti-Hallucination & Safety Gates

- **Private manuscript confidentiality**: Never transmit full draft paragraphs or unpublished text to external search APIs. `research_audit_draft` extracts DOIs/citations locally; only DOIs and concise topic keywords may be passed to `research_validate`, `research_expand`, or `research_search`.
- **Never invent "missing" references**: Every paper suggested as missing literature MUST come verbatim (title, year, DOI) from `research_expand`, `research_search`, or `thesis-memory.json`.
- **Ground every critique in evidence**: Quote the exact draft passage being critiqued and cite the exact audit flag or paper record. Never fabricate page numbers, statistics, or reviewer claims.
- **Constructive rigor**: Adopt strict Q1 standards without inventing non-existent methodological flaws; mark aspects not detailed in a draft excerpt as `needs_clarification_in_methods` rather than assuming failure.

## 5. Output Contract

Return a structured Markdown Peer Review & Defense Report:

1. **Simulated Editorial / Committee Signal** + **Audit Grounding Summary** (`total_dois`, `retracted_count`, `high_risk_count`, `untracked_count`, `rejected_cited_count`).
2. **Major Comments (Reviewer #2 Critique)** organized by the 5 axes (Citation Grounding, Argument Logic, Selection Bias, Missing Literature, Methodological Weaknesses).
3. **Prioritized Revision Matrix**:
   `| Priority (P0/P1/P2) | Axis | Draft Section / Quote | Issue & Evidence | Concrete Fix |`
4. **Missing Recent Literature Candidates** (only real papers returned by `research_expand` / `research_search`, with DOI and relevance note).
5. **Likely Defense / Reviewer #2 Questions & Response Playbook**:
   - Tough question -> Underlying concern -> Evidence-backed response strategy referencing `accepted_papers` (`keep`).

## 6. Pre-Finalization Check

Before finalizing the simulated peer review, read `references/quality-check.md` and verify all grounding, privacy, and anti-hallucination rules pass.
