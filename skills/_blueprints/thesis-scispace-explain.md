# thesis-scispace-explain Blueprint — GRADUATED

> Skill is live at `skills/thesis-scispace-explain/`. This file is a historical record.
> Real-site validation: blocked by login (2026-06-17). Use BrowserAct remote-assist for login.

# thesis-scispace-explain Blueprint

Purpose: explain a paper in SciSpace and return thesis-ready notes.

Inputs:

- paper URL, DOI, title, or uploaded paper reference
- thesis angle

Output:

- normalized paper object
- explanation sections: objective, method, sample, results, limits, usefulness

Exploration checklist:

- confirm DOI/title lookup flow
- identify when PDF upload is required and what confirmation is needed
- map safe prompt templates for objective, method, variables, results, and limitations
- capture where answers appear and how citations/source links are preserved
- verify extraction from user-provided text fallback
- test one public DOI and one no-browser generic prompt

Do not upload private PDFs without user confirmation.
Do not implement until BrowserAct Skill Forge verifies the real workflow.
