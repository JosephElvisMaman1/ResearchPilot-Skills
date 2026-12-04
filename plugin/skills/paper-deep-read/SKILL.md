---
name: paper-deep-read
description: "Critical appraisal and structured extraction for a single academic paper by DOI, arXiv ID, or user-supplied text. Resolves legal Open Access PDFs via Unpaywall and checks citation risk/retraction via CrossRef and Semantic Scholar. Use when the user asks to deep read a paper, analyze methods/sample/variables/limitations, find an OA PDF, or assess study quality for a thesis (lectura profunda, análisis crítico de artículo, evaluar paper por DOI o arXiv, extraer metodología y limitaciones, buscar PDF de acceso abierto)."
---

# Paper Deep Read

Perform a rigorous, anti-hallucination critical appraisal of a single study given a DOI, arXiv ID, title, or user-supplied manuscript/PDF text, resolving legal Open Access availability and citation health before recommending `keep`, `maybe`, or `reject`.

## 1. Purpose & When to Use

Use `paper-deep-read` when a researcher needs an in-depth methodological breakdown of one specific paper:

- Evaluating whether a candidate paper in `maybe_papers` deserves promotion to `accepted_papers` (`keep`) or exclusion to `rejected_papers` (`reject`).
- Locating a legal Open Access PDF URL via Unpaywall (`research_open_access`) and checking retraction/citation risk (`research_validate`).
- Extracting structured elements (objective, design, sample, variables, analytical methods, findings, biases/limitations, and thesis relevance) from an abstract, OA text, or user-provided excerpt.
- Preventing fabricated details when only an abstract or partial metadata is accessible by marking missing fields `needs_verification`.

## 2. Step-by-Step Methodological Workflow

1. **Identify the target paper**: Accept a DOI, `doi.org` URL, arXiv ID (e.g., `2401.12345`), paper title, or user-supplied full text / excerpt.
   - If only an arXiv ID or title is given, run `research_search` (`sources: ["arxiv", "openalex"]`) first to retrieve metadata, abstract, and any linked DOI.
2. **Validate citation integrity & risk**: Call `research_validate` with the DOI and `semantic: true` to obtain CrossRef metadata, retraction status (`update-to`), citation count, Semantic Scholar `influential_citations`, and `risk_level` (`low`, `moderate`, `high`, `unknown`).
3. **Resolve legal Open Access full text**: Call `research_open_access` with the DOI (and `email` or `RESEARCHPILOT_EMAIL`) to query Unpaywall for `is_oa`, `oa_status`, `best_pdf_url`, `best_landing_url`, and `license`.
   - Never bypass paywalls or use unauthorized shadow repositories. If `is_oa` is `false` and the user did not supply full text, analyze strictly from the accessible abstract/metadata.
4. **Extract structured critical appraisal**: Using ONLY visible evidence from the user-supplied text, retrieved OA full text, or verified abstract/metadata, populate:
   - **Objective / Research Question**
   - **Research Design** (e.g., RCT, quasi-experimental, qualitative case study, systematic review, benchmark)
   - **Sample / Corpus & Context** (size, population, setting, inclusion/exclusion)
   - **Variables / Constructs / Metrics** (independent, dependent, controls, evaluation metrics)
   - **Methods & Instruments** (statistical tests, models, qualitative coding, experimental protocol)
   - **Key Findings & Claims** (effect directions/magnitudes only if explicitly stated)
   - **Biases, Threats to Validity & Limitations** (selection bias, confounding, measurement limits, generalizability)
   - **Thesis Relevance & Screening Decision** (`keep`, `maybe`, or `reject` with rationale)
5. **Enforce explicit uncertainty**: For any field not explicitly reported in the accessible abstract or user-supplied text (common when only an abstract is available—such as exact sample attrition, covariate controls, or full-text robustness checks), explicitly set the value to `"needs_verification"` and note what requires reading the full PDF.
6. **Optional thesis memory sync**: If the user has a `thesis-memory.json`, update the paper's `decision` (`keep`, `maybe`, `reject`) and `notes` via `thesis_memory_manage` (`action: "decide"` or `"add"`).
7. **Pre-finalization check**: Read `references/quality-check.md` before returning the appraisal.

## 3. Tool Execution

### Primary (MCP)

Validate DOI, retraction status, and Semantic Scholar influential citations:

```json
{
  "tool": "research_validate",
  "arguments": {
    "doi": "10.xxxx/xxxx",
    "semantic": true,
    "use_cache": true
  }
}
```

Look up legal Open Access PDF and landing page via Unpaywall:

```json
{
  "tool": "research_open_access",
  "arguments": {
    "doi": "10.xxxx/xxxx",
    "email": "researcher@university.edu",
    "use_cache": true
  }
}
```

If starting from an arXiv ID or title without a DOI:

```json
{
  "tool": "research_search",
  "arguments": {
    "query": "<arXiv ID or exact paper title>",
    "sources": ["arxiv", "openalex"],
    "per_page": 5
  }
}
```

Optionally update `thesis-memory.json` with the screening decision:

```json
{
  "tool": "thesis_memory_manage",
  "arguments": {
    "action": "decide",
    "path": "thesis-memory.json",
    "identifier": "10.xxxx/xxxx",
    "decision": "keep",
    "notes": "Verified OA PDF; strong quasi-experimental design; sample n=...; limitation: ..."
  }
}
```

### Fallback (CLI)

```bash
# Validate DOI via CrossRef + Semantic Scholar
python3 -m researchpilot validate 10.1016/j.ijheh.2020.113629 --semantic

# Look up legal Open Access PDF via Unpaywall (requires --email or RESEARCHPILOT_EMAIL)
python3 -m researchpilot open-access 10.1016/j.ijheh.2020.113629 --email researcher@university.edu

# Search by arXiv ID or title if no DOI is known
python3 -m researchpilot search "2401.12345" --sources arxiv,openalex --per-page 5

# Record screening decision and critical-read notes in thesis-memory.json
python3 -m researchpilot memory decide thesis-memory.json "10.1016/j.ijheh.2020.113629" --decision keep --notes "Methodologically sound; verify subgroup N in full text"
```

## 4. Anti-Hallucination & Safety Gates

- **Strict `"needs_verification"` rule**: Never infer sample size, statistical significance, covariates, instruments, or limitations that are not present in the abstract or user-supplied text. Mark unseen fields explicitly as `"needs_verification"`.
- **Never fabricate DOIs, URLs, or citation metrics**: Report `best_pdf_url`, `oa_status`, `retracted`, `risk_level`, and citation counts exactly as returned by `research_open_access` and `research_validate`.
- **Retraction gate**: If `retracted: true`, immediately assign `decision: "reject"`, `risk_level: "high"`, and warn the user not to cite the paper as valid evidence.
- **Legal access & manuscript privacy**: Use only Unpaywall legal OA links, arXiv preprints, or user-provided text. Never upload private unpublished manuscripts provided by the user to external search APIs.

## 5. Output Contract

Return a structured critical appraisal (JSON or Markdown card) covering:

```json
{
  "paper": {
    "title": "...",
    "authors": [],
    "year": 2023,
    "doi": "10.xxxx/xxxx",
    "arxiv_id": null,
    "journal": "...",
    "decision": "keep | maybe | reject"
  },
  "access_and_integrity": {
    "source_basis": "full_text_supplied | oa_full_text | abstract_only | metadata_only",
    "is_oa": true,
    "oa_status": "gold | green | hybrid | bronze | closed | null",
    "best_pdf_url": "https://...",
    "best_landing_url": "https://...",
    "retracted": false,
    "risk_level": "low | moderate | high | unknown",
    "citation_count": 0,
    "influential_citations": null
  },
  "critical_appraisal": {
    "objective": "... | needs_verification",
    "research_design": "... | needs_verification",
    "sample_and_context": "... | needs_verification",
    "variables_and_metrics": "... | needs_verification",
    "methods": ["..."],
    "key_findings": ["..."],
    "biases_and_limitations": ["..."],
    "thesis_relevance": "..."
  },
  "needs_verification_fields": ["..."]
}
```

## 6. Pre-Finalization Check

Before finalizing the appraisal, read `references/quality-check.md` and confirm every verification and uncertainty rule is satisfied.
