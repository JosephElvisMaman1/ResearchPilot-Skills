---
name: thesis-scite-validate
description: Validate citation context with Scite for thesis sources. Use when the user asks whether a paper is supported, contradicted, reliable, risky, worth citing, safe to cite, or needs citation-context checking, Smart Citations, supporting citations, contrasting citations, mentioning citations, contradicted evidence, or contrasting evidence through Scite.
---

# Thesis Scite Validate

Use Scite to answer: "Is this source supported, contradicted, or safe to cite?"

## Workflow

1. Identify the paper by DOI, title, URL, or citation.
2. For live Scite interaction, use the first available browser tier:
   - **Tier 3 — Chrome MCP** (Claude Code): `mcp__Claude_in_Chrome__navigate` → `https://scite.ai/search?q=QUERY`
   - **Tier 2 — Playwright** (free, any agent): `python scripts/browser/scite_public.py "DOI_OR_TITLE" --headed`
   - **Tier 4 — BrowserAct** (optional): see `docs/setup-browseract.md`
   - **No browser or paywall hit**: run Generic Mode — fall back to `thesis-crossref-validate` for citation counts.
3. If login, paid limits, CAPTCHA, account prompts, form submissions, or account changes appear, pause and ask the user.
4. Extract supporting, contrasting, and mentioning counts when visible.
5. Capture representative citation-context notes only when visible to the user.
6. Return a citation-risk judgment for thesis use.
7. Before finalizing output, read `references/quality-check.md`.

## Output Contract

Return:

```json
{
  "platform": "Scite",
  "paper": {
    "title": "paper title",
    "doi": null,
    "url": null,
    "citation_status": {
      "counts_available": true,
      "supporting": 0,
      "contrasting": 0,
      "mentioning": 0
    },
    "decision": "keep",
    "notes": "citation risk"
  },
  "citation_context": {
    "supporting_examples": [],
    "contrasting_examples": [],
    "risk_level": "low",
    "recommended_use": "cite as background, core evidence, or avoid"
  }
}
```

`risk_level` should be `low`, `moderate`, `high`, or `unknown`.

## Generic Mode

If browsing is not available, produce a Scite validation checklist and mark all
counts as `null` with `counts_available: false`. Do not invent citation counts.

## Skill Forge Upgrade

Use BrowserAct Skill Forge after a real Scite session to capture search,
paper-opening, citation count extraction, and citation-context extraction.
