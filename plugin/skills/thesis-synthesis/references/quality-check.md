# Quality Check — Thesis Synthesis

Base rules: see `docs/quality-standards.md`, `schemas/thesis-memory.schema.json`, and `schemas/jenni-draft.schema.json`.

## Thesis Synthesis Gates

- **Accepted-Only Grounding**: Every citation in `draft` appears in `thesis-memory.json` -> `accepted_papers`. Zero citations come from `maybe_papers`, `rejected_papers`, or unverified memory.
- **Complete `source_map` Coverage**: Every factual or empirical claim in `draft` has a corresponding `source_map` entry with exact DOI/title in `sources` and an explicit status (`supported` or `needs_verification`).
- **Unsupported Claims Rejected**: Any candidate statement not backed by `accepted_papers` is excluded from `draft` and listed in `rejected_claims` or `gaps`—never disguised as `supported`.
- **Abstract vs. Full-Text Honesty**: Claims derived solely from abstracts or screening notes (without full-text verification of quantitative details) are marked `needs_verification` rather than overstated.
- **Draft Audit Clean**: `research_audit_draft` (or `python3 -m researchpilot audit`) ran against `thesis-memory.json` and shows `retracted_count == 0`, zero `rejected_in_memory` flags, and zero `untracked_in_memory` flags.
- **Safe Bibliography Export**: Any bibliography generated via `thesis_export` used `only_accepted: true` (`--only-accepted`) so rejected or unscreened papers are excluded.
