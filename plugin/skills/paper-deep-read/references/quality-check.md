# Quality Check — Paper Deep Read

Base rules: see `docs/quality-standards.md`.

## Paper-Deep-Read Specific Checks

- [ ] `research_validate` (with `semantic: true` when possible) and `research_open_access` (or `research_search` for arXiv/title) were invoked before reporting access or citation status.
- [ ] `source_basis` is explicitly declared (`full_text_supplied`, `oa_full_text`, `abstract_only`, or `metadata_only`).
- [ ] Every extraction field not directly observed in accessible text is explicitly marked `needs_verification` and listed in `needs_verification_fields`.
- [ ] Retracted papers (`retracted: true`) are flagged as `risk_level: high` and `decision: reject`.
- [ ] Only legal OA URLs returned by Unpaywall (`best_pdf_url` / `best_landing_url`) or arXiv links from `research_search` are reported.
- [ ] Screening terminology uses `keep`, `maybe`, `reject` and maps cleanly to `accepted_papers`, `maybe_papers`, and `rejected_papers`.
- [ ] Zero fabricated sample sizes, p-values, DOIs, quotes, or placeholder markers exist in the output.
