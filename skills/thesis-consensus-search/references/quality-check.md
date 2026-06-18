# Quality Check — Consensus

Base rules: see `docs/quality-standards.md`.

## Consensus-Specific

- Keep the query focused enough to be searchable in Consensus (avoid compound multi-topic queries).
- Do not invent consensus percentages or Consensus AI synthesis text.
- If Cloudflare blocks the page, retry in headed mode before reporting as failed.
- Capture the Consensus result URL when available — it is reproducible evidence of the query run.
- If more than 20 results are shown, record whether pagination was used or results were capped.
