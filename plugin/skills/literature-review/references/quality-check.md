# Quality Check — Literature Review

Base rules: see `docs/quality-standards.md` and `schemas/thesis-memory.schema.json`.

## Literature Review Gates

- **Query Transparency**: Document the exact PICO/SPIDER breakdown, query strings, `year_from`, and sources queried (`openalex`, `arxiv`).
- **Source Grounding**: Every reported paper title, author list, year, DOI, URL, and abstract must come verbatim from tool output. If `abstract` is `null`, do not summarize findings as if the paper was read.
- **Complete Screening Accounting**: Confirm `total_results` and screening counts match actual tool responses. Every screened item is assigned `keep`, `maybe`, or `reject` with a criteria-based `notes` entry.
- **No Premature Discarding**: Papers with unclear relevance or missing full text stay in `maybe_papers` (`decision: "maybe"`), not `rejected_papers`.
- **Memory Persistence Verified**: Confirm `thesis-memory.json` was updated via `thesis_memory_manage` (`add`, `decide`, `meta`, and `status`) and remains valid against `schemas/thesis-memory.schema.json`.
- **Citation Readiness Disclaimer**: Flag that `accepted_papers` (`keep`) are screened for relevance only and still require `citation-audit` validation before citation in a thesis draft.
- **Honest Failure Reporting**: Any source error in `gaps` (e.g., arXiv rate limit or OpenAlex timeout) is surfaced explicitly in the output.
