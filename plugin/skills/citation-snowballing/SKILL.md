---
name: citation-snowballing
description: Perform forward (citing) and backward (referenced) citation snowballing from accepted seed DOIs via OpenAlex, discover recurring authors-to-watch and concept clusters, persist new candidates into maybe_papers in thesis-memory.json, and propose follow-up searches. Use for English or Spanish research intents such as "citation snowballing", "expand citations", "forward and backward citations", "find related papers", "bola de nieve de citas", "rastreo de referencias", "artículos que citan a", or "ampliar bibliografía desde semillas".
---

# Citation Snowballing

Systematic forward and backward citation-graph expansion from validated seed papers to surface foundational antecedents, recent follow-up studies, key authors, and emergent concept clusters.

## 1. Purpose & When to Use

Use this skill after you have at least 1–5 strong `keep` seed DOIs (ideally from `accepted_papers` in `thesis-memory.json`) and want to uncover papers missed by keyword search:

- **Backward snowballing (`direction: "backward"`)**: Inspect works referenced by your seed papers to recover seminal theory, foundational methods, or earlier empirical baselines.
- **Forward snowballing (`direction: "forward"`)**: Inspect newer papers that cite your seed papers to capture replications, extensions, critiques, and state-of-the-art benchmarks.
- **Bidirectional expansion (`direction: "both"`)**: Combine both directions in a single pass, deduplicate results, extract `authors_to_watch` and `concept_clusters`, stage candidates into `maybe_papers`, and generate `next_searches`.

## 2. Step-by-step Methodological Workflow

1. **Select Validated Seed DOIs**:
   - Prefer `accepted_papers` from `thesis-memory.json` that have verified DOIs (exclude any `rejected_papers` or retracted seeds).
   - Select 2–5 representative, non-retracted seed DOIs covering core perspectives on the topic.
2. **Execute Citation Graph Expansion**:
   - Call `research_expand` with `dois`, `direction` (`"both"`, `"forward"`, or `"backward"`), `per_page` (default `20`), and optional `year_from` (recommended for forward sweeps focused on recent literature).
3. **Classify Relationship & Screen Candidates**:
   - Review `related_papers` returned by OpenAlex and tag each candidate's `relationship` accurately where evidence supports it (`direct_continuation`, `adjacent_method`, `background`, or `out_of_scope`).
   - Keep all unscreened or promising candidates at `decision: "maybe"` so they enter `maybe_papers` for careful abstract/full-text review rather than auto-accepting unverified nodes.
   - Mark clearly irrelevant nodes `decision: "reject"` with a brief exclusion note.
4. **Harvest Authors-to-Watch & Concept Clusters**:
   - Inspect `authors_to_watch` (authors appearing across multiple related works) and `concept_clusters` (recurring OpenAlex concepts).
   - Formulate concrete follow-up search queries (`next_searches`) from high-signal concept clusters and author names.
5. **Persist Candidates & Discovery Metadata to Thesis Memory**:
   - Add newly discovered candidates to `thesis-memory.json` via `thesis_memory_manage` (`action: "add"`). Existing DOIs/titles are automatically deduplicated across buckets.
   - Append `authors_to_watch`, useful `concept_clusters`, and new `open_questions` via `thesis_memory_manage` (`action: "meta"`).
6. **Optional Follow-Up Search / Validation**:
   - Propose (or run, if requested) `research_search` using `next_searches`.
   - Route any candidate promoted to `keep` through `citation-audit` before citing in a draft.
7. **Pre-Finalization Quality Check**:
   - Before delivering the expansion report, read `references/quality-check.md` and verify every item.

## 3. Tool Execution

### Primary (MCP)

Use the `researchpilot` MCP server tools:

1. **Check current seed inventory**:
   - `thesis_memory_manage`:
     - `action: "status"`, `path: "thesis-memory.json"`
2. **Expand citation graph from seed DOIs**:
   - `research_expand`:
     - `dois: ["10.xxxx/seed1", "10.yyyy/seed2"]`
     - `direction: "both"` (`"forward"` | `"backward"` | `"both"`)
     - `per_page: 20`
     - `year_from: 2018` (optional filter)
3. **Persist new candidates into `maybe_papers` and save discovery metadata**:
   - `thesis_memory_manage`:
     - `action: "add"`, `path: "thesis-memory.json"`, `papers: [...]` (ensure `decision: "maybe"` for unscreened candidates so they land in `maybe_papers`)
     - `action: "meta"`, `path: "thesis-memory.json"`, `authors: [...]`, `keywords: [...]`, `open_questions: [...]`
4. **Optional follow-up keyword search from `next_searches`**:
   - `research_search`:
     - `query: "<proposed follow-up query>"`, `sources: ["openalex", "arxiv"]`

### Fallback (CLI)

If MCP tools are unavailable, run the `researchpilot` Python CLI directly:

```bash
# 1. Expand seed DOIs (forward + backward) via OpenAlex and save JSON
python3 -m researchpilot expand "10.xxxx/seed1" "10.yyyy/seed2" --direction both --per-page 20 --year-from 2018 > expand_results.json

# 2. Add newly discovered candidates (staged as maybe_papers) to thesis memory
# Note: ensure the input JSON has a top-level "papers" array (or copy "related_papers" to "papers")
python3 -c 'import json; d=json.load(open("expand_results.json")); json.dump({"papers": d["related_papers"]}, open("expand_papers.json","w"), indent=2)'
python3 -m researchpilot memory add thesis-memory.json expand_papers.json

# 3. Record authors-to-watch and concept-cluster keywords in thesis memory
python3 -m researchpilot memory meta thesis-memory.json --author "<Author Name>" --keyword "<Concept Cluster>"

# 4. Run a proposed follow-up search if requested
python3 -m researchpilot search "<concept cluster query>" --sources openalex,arxiv --year-from 2018 --per-page 10

# 5. Inspect updated thesis memory summary
python3 -m researchpilot memory status thesis-memory.json
```

## 4. Anti-Hallucination & Safety Gates

- **Never fabricate citation links or counts**: Only report `seed_papers`, `related_papers`, `cited_by_count`, `authors_to_watch`, and `concept_clusters` actually returned by `research_expand`.
- **Do not auto-accept snowballed papers**: Newly discovered papers enter `maybe_papers` (`decision: "maybe"`). They must still be screened for relevance and validated via `citation-audit` before promotion to `accepted_papers` (`keep`).
- **Disambiguate unresolved seeds**: If a seed DOI fails to resolve to an OpenAlex ID (`openalex_id: null`), explicitly report that forward/backward expansion could not run for that seed rather than claiming zero citations.
- **OpenAlex concept caveats**: OpenAlex `concepts` are machine-assigned; treat `concept_clusters` and `next_searches` as exploratory leads, not ground-truth taxonomy labels.
- **Citation count caveats**: `cited_by_count` reflects total citations, not supporting vs. contrasting evidence.
- **Privacy gate**: Ask the user before sharing any private thesis hypotheses, unpublished manuscripts, or confidential research notes with external tools. Standard DOI-based OpenAlex graph queries do not expose private draft prose.

## 5. Output Contract

Return structured expansion output compliant with `schemas/openalex-expand.schema.json` alongside updated `schemas/thesis-memory.schema.json` counts:

```json
{
  "platform": "OpenAlex",
  "seed_papers": [
    {
      "title": "Exact seed title",
      "doi": "10.xxxx/seed1",
      "openalex_id": "https://openalex.org/W..."
    }
  ],
  "related_papers": [
    {
      "title": "Exact related paper title",
      "authors": ["Author A"],
      "year": 2022,
      "doi": "10.xxxx/related1",
      "url": "https://openalex.org/W...",
      "cited_by_count": 34,
      "relationship": "direct_continuation | adjacent_method | background | out_of_scope",
      "decision": "maybe",
      "notes": "Discovered via forward/backward expansion from seed1"
    }
  ],
  "authors_to_watch": ["Recurring Author"],
  "concept_clusters": ["Concept A", "Concept B"],
  "next_searches": ["proposed follow-up query 1"],
  "memory_update": {
    "path": "thesis-memory.json",
    "added_to_maybe": 0,
    "skipped_duplicates": 0
  }
}
```

## 6. Pre-Finalization Check

Before delivering the final output, read `references/quality-check.md` and confirm every item passes.
