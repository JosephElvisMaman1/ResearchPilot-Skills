# GitHub Publishing Notes

Before publishing:

- Add the CI badge to `README.md` after the GitHub remote exists.
- Confirm no private files are staged.
- Run `python scripts/validate_repo.py`.
- Run `python scripts/test_skill_prompts.py`.
- Keep examples synthetic or anonymized.
- Use issues to track platform skills before implementation.

Suggested labels:

- `platform:consensus`
- `platform:scispace`
- `platform:scite`
- `platform:researchrabbit`
- `platform:jenni`
- `privacy`
- `schema`
- `good-first-skill`
