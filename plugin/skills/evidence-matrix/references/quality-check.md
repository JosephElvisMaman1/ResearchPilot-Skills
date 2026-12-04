# Quality Check — Evidence Matrix

Base rules: see `docs/quality-standards.md`.

## Evidence-Matrix Specific Checks

- [ ] `thesis_memory_manage` (`status`) and `thesis_export` (`format: "matrix"`) — or equivalent CLI commands — were run directly against the target JSON file.
- [ ] PRISMA-lite counts (`Identified`, `Deduplicated` / `Unique`, `Accepted`, `Maybe`, `Rejected`) match the exact counts in `thesis-memory.json` with zero rounding or invented totals.
- [ ] Decision labels strictly use `keep`, `maybe`, and `reject`, matching `accepted_papers`, `maybe_papers`, and `rejected_papers`.
- [ ] Every row's `Design / Methods`, `Sample / Context`, `Key Claims`, `Limitations`, and `DOI` is traceable to the paper object in memory; missing fields are marked `Not reported in memory` or `needs_verification`.
- [ ] `only_accepted` scope is stated explicitly (`accepted_papers` only vs. full screening matrix).
- [ ] Pipe characters (`|`) inside Markdown table cells are escaped (`\|`) so table rendering does not break.
- [ ] Zero fabricated DOIs, sample sizes, findings, or placeholder markers exist in the output.
