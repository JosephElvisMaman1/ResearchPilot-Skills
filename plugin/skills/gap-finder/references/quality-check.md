# Quality Check — Gap Finder

Base rules: see `docs/quality-standards.md`.

## Gap-Finder Specific Checks

- [ ] Active mode is explicitly stated: **Mode A (Pre-Search Framing)** or **Mode B (Post-Screening Gap Synthesis)**.
- [ ] In Mode A, the chosen framework (`PICO`, `SPIDER`, or `PCC`) matches the methodological intent, and boolean queries are executable in `research_search`.
- [ ] In Mode B, every synthesized gap cites concrete `accepted_papers` (`Author`, `Year`, `DOI`) and their actual `limitations` or `claims` from `thesis-memory.json`.
- [ ] Novelty claims are scoped honestly to the screened corpus and any executed `research_expand` / `research_search` checks (never claiming absolute global absence without verification).
- [ ] Unscreened `maybe_papers` that could affect a gap conclusion are explicitly flagged as `needs_verification`.
- [ ] `open_questions` and `useful_keywords` added to `thesis-memory.json` use `thesis_memory_manage` (`meta`) without overwriting existing screening decisions (`keep`, `maybe`, `reject`).
- [ ] Zero fabricated DOIs, citation counts, search yields, or placeholder markers exist in the output.
