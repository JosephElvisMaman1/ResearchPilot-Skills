---
name: thesis-scispace-explain
description: Explain papers with SciSpace for thesis use. Use when the user asks to understand a paper, PDF, DOI, abstract, method, results, limitations, variables, sample, or how a source supports a thesis section using SciSpace or paper-explainer workflows.
---

# Thesis SciSpace Explain

Use SciSpace to turn a paper into thesis-ready understanding.

## Workflow

1. Identify the paper by DOI, title, URL, abstract, or user-provided PDF reference.
2. Ask before uploading private PDFs or sending unpublished thesis text to a web app.
3. SciSpace requires login — browser automation alone is not enough. Use the first available path:
   - **With account + Chrome MCP** (Claude Code): `mcp__Claude_in_Chrome__navigate` → `https://scispace.com`
   - **With account + BrowserAct** (optional): see `docs/setup-browseract.md`
   - **No account or login blocked**: explain the paper directly from the abstract and any available text. Do NOT claim SciSpace was used.
4. If login, CAPTCHA, paid limits, account prompts, form submissions, or account changes appear, pause and ask the user.
5. Extract the paper's objective, design, sample, variables, methods, findings, limitations, and thesis relevance.
6. Preserve uncertainty. If SciSpace output is vague, mark what needs manual verification.
7. Before finalizing output, read `references/quality-check.md`.

## Output Contract

Return:

```json
{
  "platform": "SciSpace",
  "paper": {
    "title": "paper title",
    "authors": [],
    "year": null,
    "doi": null,
    "url": null,
    "methods": [],
    "limitations": [],
    "decision": "maybe",
    "notes": "thesis relevance"
  },
  "explanation": {
    "objective": "",
    "design": "",
    "sample": "",
    "variables": [],
    "results": [],
    "use_in_thesis": "",
    "needs_verification": []
  }
}
```

## Generic Mode

If browsing is not available, explain only from the text the user provided.
Do not claim SciSpace was consulted. Suggest exact questions to ask SciSpace.

## Skill Forge Upgrade

Use BrowserAct Skill Forge after a real SciSpace session to capture stable
steps for searching, opening a paper, asking explanation prompts, and extracting
the answer.
