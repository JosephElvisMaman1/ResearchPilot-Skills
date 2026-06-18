# thesis-scite-validate Blueprint — GRADUATED

> Skill is live at `skills/thesis-scite-validate/`. This file is a historical record.
> Real-site validation: partial pass — public assistant loads, full context requires trial/login (2026-06-17).

# thesis-scite-validate Blueprint

Purpose: check citation context for a paper in Scite.

Inputs:

- DOI, title, or URL

Output:

- paper object with `citation_status`
- sample supporting, contrasting, and mentioning notes when visible
- risk note for weak or heavily contrasted papers

Exploration checklist:

- confirm DOI/title search flow
- locate supporting, contrasting, and mentioning counts
- capture representative citation-context snippets visible to the user
- document paid-limit/paywall states and fallback behavior
- define risk-level mapping from visible evidence
- test one public DOI and one no-browser generic prompt

Do not bypass paid limits.
Do not implement until BrowserAct Skill Forge verifies the real workflow.
