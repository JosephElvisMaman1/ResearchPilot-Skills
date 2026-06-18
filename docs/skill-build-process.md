# Skill Build Process

Build one skill at a time.

1. Define the thesis task in plain language.
2. Open the target platform with BrowserAct.
3. Confirm login state without exposing credentials.
4. Explore the page with BrowserAct Skill Forge.
5. Prefer internal page APIs when stable; fall back to DOM only when needed.
6. Generate the skill files.
7. Normalize output to the shared schemas.
8. Test with one small example.
9. Run `ponytail-review` to remove over-engineering before publishing.

Never invent selectors, API endpoints, or account capabilities. If a paid
feature or login blocks exploration, document it as a limitation.

## Create vs Upgrade

Create an MVP skill when the platform workflow is known but not yet explored.
It must include triggers, safety gates, generic-mode behavior, and an output
contract.

Upgrade a skill only after BrowserAct Skill Forge verifies the real workflow.
The upgrade must include the evidence listed in the README Upgrade Readiness
section.

## Skill Anatomy

- `SKILL.md`: triggers, workflow, safety gates, output contract, generic mode.
- `references/`: quality checks, exploration notes, or platform-specific details loaded only when needed.
- `scripts/`: deterministic helpers only when repeated code is actually needed.
- `assets/`: templates or static assets used by the skill output.
- `agents/openai.yaml`: UI metadata; keep it aligned with `SKILL.md`.

## Blueprint Graduation

To graduate a blueprint into an installable skill:

1. Run the Skill Creator initializer.
2. Move the blueprint intent into concise `SKILL.md` instructions.
3. Add a quality-check reference.
4. Add or update trigger coverage in `scripts/test_skill_prompts.py`.
5. Validate with `python scripts/validate_repo.py`.
6. Validate the skill folder with Codex's `quick_validate.py`.

## Forward Testing

Use generic prompts that do not leak expected answers. Example:

```text
Use thesis-consensus-search to plan a Consensus evidence search for this thesis question: [question].
```

For live browsing tests, use synthetic or non-sensitive queries first.
