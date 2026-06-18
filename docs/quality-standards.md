# Quality Standards

Shared rules for all thesis research skills. Each skill's `references/quality-check.md`
adds platform-specific rules on top of these.

## Base Rules

- If live browsing was not used, label the response as a search plan or generic-mode output.
- Never invent platform results, paper counts, percentages, DOI values, or citation counts.
- Mark each paper as `keep`, `maybe`, or `reject`.
- Do not claim a platform was consulted unless BrowserAct actually opened it.
- `maybe` papers go to `thesis-memory.maybe_papers`. Do not discard them.
- Send `keep` papers to `thesis-scite-validate` before citing in any draft.
- Preserve uncertainty: if platform output is vague, mark what needs manual verification.

## BrowserAct Version

See `docs/setup-browseract.md` for the current installed version and browser configuration.
Skills must not hardcode `--skill-version` values. Load the version from `setup-browseract.md`
or use whatever version is active in the local installation.

## Output Schema References

| Skill | Schema |
| --- | --- |
| `thesis-consensus-search` | `schemas/evidence-card.schema.json` |
| `thesis-scispace-explain` | `schemas/scispace-explain.schema.json` |
| `thesis-scite-validate` | `schemas/scite-validate.schema.json` |
| `thesis-researchrabbit-expand` | `schemas/openalex-expand.schema.json` (same structure as OpenAlex expand) |
| `thesis-jenni-draft` | `schemas/jenni-draft.schema.json` |
| `thesis-research-router` | `schemas/router-output.schema.json` |
| `thesis-openalex-search` | `schemas/openalex-search.schema.json` |
| `thesis-crossref-validate` | `schemas/crossref-validate.schema.json` |
| `thesis-openalex-expand` | `schemas/openalex-expand.schema.json` |
| Shared paper object | `schemas/paper.schema.json` |
| Session memory | `schemas/thesis-memory.schema.json` |
