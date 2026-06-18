# Testing

Use these generic prompts after installing the skills.

## Trigger Tests

Consensus:

```text
Use Consensus to find evidence for my thesis question: does simulation-based education improve nursing students' clinical decision-making?
```

SciSpace:

```text
Explain this paper for my thesis using SciSpace: DOI 10.0000/example-study.
```

Scite:

```text
Check in Scite whether this paper is safe to cite: 10.0000/example-study.
```

ResearchRabbit:

```text
Use ResearchRabbit to expand these seed papers into related authors and clusters.
```

Jenni:

```text
Use Jenni to turn these accepted evidence cards into a literature review paragraph.
```

Router:

```text
I need a full thesis workflow: find evidence, validate the strongest papers, expand related literature, then draft notes.
```

## Expected Behavior

- If no live browser is available, the skill must say it is producing a plan or generic-mode output.
- It must not invent platform results.
- It must ask before login, CAPTCHA, uploads, form submissions, account changes, or sending private thesis text.
- It must preserve normalized output fields.

## Upgrade Tests

When a skill is upgraded with BrowserAct Skill Forge output, add one prompt that
exercises the verified path and one prompt that exercises fallback behavior.
Use synthetic or anonymized data.

## Real-Site Smoke Test

Latest real-site validation is recorded in
[BrowserAct validation log](browseract-validation-log.md).

Known status from the 2026-06-17 test:

| Skill | Platform | Status |
| --- | --- | --- |
| `thesis-consensus-search` | Consensus | Pass with public results for altitude correction, hemoglobin, anemia, Puno, Peru. |
| `thesis-scispace-explain` | SciSpace | Site loads; paper workflow blocked by sign-up/login dialog. |
| `thesis-scite-validate` | Scite | Partial pass; public assistant starts a cited answer, full response blocked by trial/login. |
| `thesis-researchrabbit-expand` | ResearchRabbit | Site and app load; literature map blocked by login. |
| `thesis-jenni-draft` | Jenni | Site loads; writing workspace blocked by registration/login. |
| `thesis-research-router` | Router | Pass as orchestration plan using the observed platform status. |

For login-blocked tests, use BrowserAct `remote-assist` so the user can enter
credentials, OAuth, CAPTCHA, or 2FA manually.
