# Quality Check — Citation Audit

Base rules: see `docs/quality-standards.md` and `schemas/crossref-validate.schema.json`.

## Citation Audit Gates

- **Retraction Zero-Tolerance**: Every DOI with `retracted: true` is immediately set to `decision: "reject"` in `thesis-memory.json` with `recommended_use: "do not cite — retracted"` and highlighted prominently to the user.
- **Exact Risk Levels**: Only use the schema-valid values `low`, `moderate`, `high`, or `unknown`. Never downgrade `unknown` or `high` risk to `low` without verified CrossRef/Semantic Scholar evidence.
- **No Fabricated Polarity**: CrossRef and Semantic Scholar do not provide supporting vs. contrasting citation sentiment; leave `supporting` and `contrasting` as `null` rather than inventing counts.
- **Error & Missing-DOI Honesty**: Any DOI that failed CrossRef resolution (`errors[]`) or any paper lacking a DOI is explicitly reported as unverified (`risk_level: "unknown"`).
- **Draft Audit Coverage**: When auditing draft text, verify that all `retracted_doi`, `high_risk_doi`, `rejected_in_memory`, and `untracked_in_memory` flags are reported verbatim.
- **Memory Sync Confirmed**: Confirm `thesis-memory.json` reflects all post-audit `reject` and verification note updates.
