---
name: thesis-researchrabbit-expand
description: Expand thesis literature maps with ResearchRabbit. Use when the user asks for related papers, seed-paper expansion, author networks, literature clusters, citation trails, similar work, snowballing, forward citation chasing, backward citation chasing, co-citation, bibliography expansion, or research mapping through ResearchRabbit.
---

# Thesis ResearchRabbit Expand

Use ResearchRabbit to expand good seed papers into a literature map.

## Workflow

1. Start from one or more seed papers already marked `keep` or `maybe`.
2. ResearchRabbit requires login — browser automation alone is not enough. Use the first available path:
   - **With account + Chrome MCP** (Claude Code): `mcp__Claude_in_Chrome__navigate` → `https://app.researchrabbit.ai/`
   - **With account + BrowserAct** (optional): see `docs/setup-browseract.md`
   - **No account or login blocked**: skip this skill — invoke `thesis-openalex-expand` instead (same citation graph, no account needed).
3. Ask before adding items to an account library, changing collections, or uploading private files.
4. If login, CAPTCHA, paid limits, account prompts, form submissions, or account changes appear, pause and ask the user.
5. Extract related papers, recurring authors, clusters, and next-search ideas.
6. Mark whether each result is a direct continuation, adjacent method, background source, or out-of-scope.
7. Before finalizing output, read `references/quality-check.md`.

## Output Contract

Return:

```json
{
  "platform": "ResearchRabbit",
  "seed_papers": [],
  "related_papers": [
    {
      "title": "paper title",
      "authors": [],
      "year": null,
      "doi": null,
      "url": null,
      "decision": "maybe",
      "notes": "why it is related"
    }
  ],
  "authors_to_watch": [],
  "clusters": [],
  "next_searches": []
}
```

## Generic Mode

If browsing is not available, produce a literature expansion plan:
seed criteria, cluster labels, author tracking fields, and follow-up queries.
Do not claim ResearchRabbit was consulted.

## Skill Forge Upgrade

Use BrowserAct Skill Forge after a real ResearchRabbit session to capture how
seed papers are located, how related work appears, and how clusters are read.
