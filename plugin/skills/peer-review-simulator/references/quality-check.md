# Quality Check — Peer Review Simulator

Base rules: see `docs/quality-standards.md`.

## Peer-Review-Simulator Specific Checks

- [ ] `research_audit_draft` (or `python3 -m researchpilot audit`) was executed **before** generating the review so all citation, retraction, `rejected_papers`, and untracked-source critiques are tool-grounded.
- [ ] Every "missing recent literature" recommendation is backed by an actual title, year, and DOI returned by `research_expand`, `research_search`, or present in `thesis-memory.json` — zero fabricated references.
- [ ] Selection-bias checks reference actual `accepted_papers` (`keep`), `maybe_papers` (`maybe`), and `rejected_papers` (`reject`) in `thesis-memory.json` when available.
- [ ] Every critique quotes or points to a specific passage/section of the draft and separates confirmed flaws from `needs_clarification_in_methods`.
- [ ] Private draft text was never sent to external search queries; only DOIs and concise topic keywords were queried online.
- [ ] Prioritized revision items (`P0` / `P1` / `P2`) and defense questions include actionable, evidence-backed remediation or response strategies.
- [ ] Zero fabricated DOIs, counts, quotes, or placeholder markers exist in the review.
