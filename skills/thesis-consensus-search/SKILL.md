---
name: thesis-consensus-search
description: Search Consensus for thesis evidence and normalize results into evidence cards. Use when the user asks for evidence, consensus, research findings, claims, papers, systematic background, or literature support from Consensus for a thesis, dissertation, article, or academic question.
---

# Thesis Consensus Search

Use Consensus to answer: "What does the evidence say about this question?"

## Workflow

1. Parse the research question, population, intervention/exposure, outcome, and constraints.
2. If the user provided only a broad topic, rewrite it into 2-4 searchable academic questions before browsing.
3. For live Consensus results, use the first available browser tier:
   - **Tier 3 — Chrome MCP** (Claude Code): `mcp__Claude_in_Chrome__navigate` → `https://consensus.app/search/QUERY/`
   - **Tier 2 — Playwright** (free, any agent): `python scripts/browser/consensus_search.py "QUERY" --headed`
   - **Tier 4 — BrowserAct** (optional): see `docs/setup-browseract.md`
   - **No browser**: run Generic Mode — produce a search plan and fall back to `thesis-openalex-search`.
4. Ask before submitting private thesis text, unpublished work, personal data, or identifiable project details to Consensus/search forms.
5. If login, CAPTCHA, paid limits, account prompts, form submissions, or account changes appear, pause and ask the user.
6. Prefer visible page data and page network responses already available to the logged-in user. Do not bypass access controls.
7. Return normalized evidence cards. Do not overstate certainty.
8. Before finalizing output, read `references/quality-check.md`.

## Output Contract

Return:

```json
{
  "query": "focused research question",
  "platform": "Consensus",
  "summary": "one paragraph evidence synthesis",
  "papers": [
    {
      "title": "paper title",
      "authors": [],
      "year": 2024,
      "doi": null,
      "url": null,
      "claims": [],
      "methods": [],
      "limitations": [],
      "decision": "keep",
      "notes": "how this helps the thesis"
    }
  ],
  "gaps": []
}
```

`decision` must be `keep`, `maybe`, or `reject`.

## Generic Mode

If browsing is not available, produce:

- search questions to run in Consensus
- inclusion/exclusion criteria
- extraction table template
- what to verify later in Scite or SciSpace

Clearly label it as a search plan, not live Consensus results.

## Skill Forge Upgrade

When the user wants this skill to operate reliably on the real site, use
BrowserAct Skill Forge to explore Consensus and replace this generic workflow
with verified selectors, network endpoints, or DOM extraction steps.
