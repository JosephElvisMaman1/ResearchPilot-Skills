# Contributing to ResearchPilot

Thanks for improving ResearchPilot. This guide covers the three main contribution paths.

## Ways to contribute

- **Report a bug** — open an issue with the skill name, what you ran, and what happened
- **Add a new skill** — follow the blueprint in `skills/_blueprints/`
- **Improve an existing skill** — fix a prompt, update a schema, add a fallback tier
- **Share a workflow** — add an example to `examples/`

## Before opening a PR

1. Run the validator:
   ```bash
   python scripts/validate_repo.py
   ```
2. If you touched a Python script, confirm it runs on Python 3.9+ with no `pip install`:
   ```bash
   python scripts/api/openalex_search.py "test query"
   ```
3. If you added a new skill, add it to the skills count check in `scripts/validate_repo.py`.

## Skill structure

Each skill lives in `skills/<name>/` and requires:

```
skills/<name>/
  SKILL.md          # instructions for the AI agent
  agents/
    openai.yaml     # display_name, short_description, default_prompt
  references/
    quality-check.md
```

Copy `skills/_blueprints/skill-template.md` as your starting point.

## Schema changes

All output schemas live in `schemas/`. Use relative `$id` values (e.g. `"paper.schema.json"`), not absolute URLs. All schemas must use `"$schema": "https://json-schema.org/draft/2020-12/schema"`.

## Questions

Open a GitHub Discussion or file an issue — no question is too small.
