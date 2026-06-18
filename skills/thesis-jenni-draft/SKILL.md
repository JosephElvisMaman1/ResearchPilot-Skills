---
name: thesis-jenni-draft
description: Draft thesis sections with Jenni from structured evidence cards. Use when the user asks to write, rewrite, improve, outline, or polish thesis prose using Jenni AI, especially academic writing, citation mapping, paragraph draft, literature review, background, discussion, and evidence-based academic paragraphs.
---

# Thesis Jenni Draft

Use Jenni as a writing workspace after evidence has been selected.

## Workflow

1. Confirm the target section: background, literature review, methods, results, discussion, or conclusion.
2. Use only accepted evidence cards unless the user asks for exploratory drafting.
3. Ask before sending private thesis text, unpublished work, or personal data to Jenni.
4. Jenni requires login — browser automation alone is not enough. Use the first available path:
   - **With account + Chrome MCP** (Claude Code): `mcp__Claude_in_Chrome__navigate` → `https://app.jenni.ai`
   - **With account + BrowserAct** (optional): see `docs/setup-browseract.md`
   - **No account or login blocked**: draft directly from accepted evidence cards in chat. Do NOT claim Jenni was used. Return the same JSON output format.
5. If login, CAPTCHA, paid limits, account prompts, draft form submissions, uploads, or account changes appear, pause and ask the user.
6. Keep citation mapping visible: every claim in the draft should trace back to one or more evidence cards.
7. Return draft text plus source mapping and unresolved gaps.
8. Before finalizing output, read `references/quality-check.md`.

## Output Contract

Return:

```json
{
  "platform": "Jenni",
  "section": "literature review",
  "draft": "academic prose",
  "source_map": [
    {
      "claim": "draft claim",
      "sources": ["paper title or DOI"],
      "status": "supported"
    }
  ],
  "gaps": [],
  "revision_notes": []
}
```

## Generic Mode

If browsing is not available, draft directly in chat from user-provided evidence
cards. Do not claim Jenni was used. Suggest what to paste into Jenni later.

## Skill Forge Upgrade

Use BrowserAct Skill Forge after a real Jenni session to capture project
opening, prompt entry, draft extraction, and citation handling.
