# thesis-consensus-search Blueprint — GRADUATED

> Skill is live at `skills/thesis-consensus-search/`. This file is a historical record.
> Real-site validation: pass (Consensus, 2026-06-17). See `docs/browseract-validation-log.md`.

# thesis-consensus-search Blueprint

Purpose: search Consensus for evidence related to a thesis question and return
normalized evidence cards.

Inputs:

- research question
- optional inclusion criteria
- optional exclusion criteria
- optional year range

Output:

- `schemas/evidence-card.schema.json`

Exploration checklist:

- confirm login state if needed
- identify search input and result list
- capture result fields visible to the user
- inspect network requests for structured result data
- verify pagination or infinite scroll
- test one query

Skill Forge upgrade path still open for stable selectors and network extraction.

