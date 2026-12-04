# Quality Check — Claim Verifier

Base rules: see `docs/quality-standards.md`.

## Claim-Verifier Specific Checks

- [ ] `research_audit_draft` (or `python3 -m researchpilot audit`) was executed with `verify_online: true` whenever online checks were requested; if offline, all online fields are explicitly marked `unverified` (never guessed).
- [ ] Every DOI flag (`retracted_doi`, `doi_verification_failed`, `rejected_in_memory`, `untracked_in_memory`, `high_risk_doi`) from tool output is surfaced verbatim without hiding warnings.
- [ ] `accepted_papers` (`keep`), `maybe_papers` (`maybe`), and `rejected_papers` (`reject`) statuses are reported accurately using canonical schema terms.
- [ ] Metadata verification (DOI exists) is clearly separated from semantic claim verification (abstract/claims actually support the draft sentence).
- [ ] Any claim whose source lacks an abstract or accessible full text is marked `unverified` (`needs_verification`) rather than assumed supported.
- [ ] No private draft paragraphs were sent to external search queries; only DOIs or bibliographic strings were queried online.
- [ ] If the draft uses LaTeX `\cite{...}` keys without parenthetical `(Author, Year)` text, this limitation of regex extraction is noted and `.bib` entries were checked separately if available.
- [ ] Zero fabricated DOIs, counts, quotes, or placeholder markers appear in the report.
