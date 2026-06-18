# thesis-research-router Blueprint — GRADUATED

> Skill is live at `skills/thesis-research-router/`. This file is a historical record.
> Router now orchestrates platform skills via Skill tool invocations. See SKILL.md.

# thesis-research-router Blueprint

Purpose: route thesis tasks to the right platform skill.

Routing:

- Evidence overview -> `thesis-consensus-search`
- Paper explanation -> `thesis-scispace-explain`
- Citation risk -> `thesis-scite-validate`
- Literature expansion -> `thesis-researchrabbit-expand`
- Drafting -> `thesis-jenni-draft`

The router should not browse by itself unless no platform skill exists.
Do not implement until at least two platform skills are verified.

Exploration and upgrade checklist:

- keep generic routing until at least two platform skills are verified
- add real handoff JSON examples from verified platform outputs
- document what happens when companion skills are not installed
- test single-platform requests, full-pipeline requests, and no-browser generic routing
- verify it never sends private text to a platform without the selected skill's safety gate
