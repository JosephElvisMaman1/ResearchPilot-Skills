# Quality Check — Citation Snowballing

Base rules: see `docs/quality-standards.md` and `schemas/openalex-expand.schema.json`.

## Citation Snowballing Gates

- **Seed Integrity**: Confirm every seed DOI came from non-retracted, verified sources (prefer `accepted_papers`), and report any seed whose `openalex_id` failed to resolve.
- **No Unscreened Auto-Acceptance**: All newly discovered related works are staged as `decision: "maybe"` in `thesis-memory.maybe_papers` (or `reject` if clearly out of scope) until screened and audited.
- **Deduplication Verified**: Confirm `related_papers` were deduplicated against existing `accepted_papers`, `maybe_papers`, and `rejected_papers` in `thesis-memory.json`.
- **Grounded Discovery Signals**: `authors_to_watch` and `concept_clusters` must derive strictly from the returned expansion graph—never invent author importance or thematic clusters.
- **Actionable Next Searches**: Follow-up queries in `next_searches` are clearly marked as proposed searches (not already-executed results) unless `research_search` was actually run.
- **Schema Compliance**: Output conforms to `schemas/openalex-expand.schema.json` (`relationship` in `direct_continuation | adjacent_method | background | out_of_scope`), and `thesis-memory.json` remains valid against `schemas/thesis-memory.schema.json`.
