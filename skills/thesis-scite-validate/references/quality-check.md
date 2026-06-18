# Quality Check — Scite

Base rules: see `docs/quality-standards.md`.

## Scite-Specific

- Never invent supporting, contrasting, or mentioning counts. If counts are not visible, set `counts_available: false` and all counts to `null`.
- Scite's public assistant may start a synthesis but block the full response. Mark partial output clearly.
- `risk_level` must be derived from visible evidence only: high contrasting → "high", mostly supporting → "low", no counts → "unknown".
- Citation-context snippets must come from what Scite shows, not from the paper itself.
- If the DOI resolves to a different paper in Scite than expected, flag the mismatch before reporting.
