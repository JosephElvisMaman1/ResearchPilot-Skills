# Free Tools — No Subscription Required

This suite works without any paid subscription. Three execution tiers are available
depending on what tools the AI agent has access to.

## Tier 1 — Free APIs (recommended, works everywhere)

No browser. No account. Call from any AI CLI: Claude, Codex, Gemini CLI, or plain Python.

| Need | Free skill | API used |
| --- | --- | --- |
| Find evidence papers | `thesis-openalex-search` | OpenAlex (openalex.org) |
| Validate citation count | `thesis-crossref-validate` | CrossRef + Semantic Scholar |
| Expand literature map | `thesis-openalex-expand` | OpenAlex citation graph |

Run Python scripts directly (no extra dependencies):

```bash
# Find evidence
python scripts/api/openalex_search.py "cognitive load theory online learning"

# Validate a DOI
python scripts/api/crossref_validate.py "10.1016/j.ijheh.2020.113629" --semantic

# Expand from seed papers
python scripts/api/openalex_expand.py "10.1016/j.ijheh.2020.113629" --direction both
```

All scripts use Python stdlib only. No `pip install` needed.

## Tier 2 — Free Browser Automation (Playwright)

For platforms that need a real browser. Playwright is free and open source.

Setup (one time per machine):
```bash
pip install playwright
playwright install chromium
```

Available scripts:
```bash
# Search Consensus (public results, no login needed for basic queries)
python scripts/browser/consensus_search.py "research question" --headed
```

Note: Playwright extraction depends on site DOM structure. If a site updates its layout,
selectors may break. Use Tier 1 API skills when possible for stable output.

## Tier 3 — Chrome MCP (Claude Code users only)

If you use Claude Code, the Chrome MCP is already available. Platform skills use it when
BrowserAct is not installed. In SKILL.md workflows, "Chrome MCP mode" means using the
built-in `mcp__Claude_in_Chrome__*` tools.

## Tier 4 — BrowserAct (optional paid upgrade)

BrowserAct adds persistent browser profiles, Skill Forge, and remote-assist for
login/CAPTCHA handling. Install it only if you need those features.

See `docs/setup-browseract.md`.

## Platform Skills vs Free API Skills

The original platform skills (Consensus, SciSpace, Scite, ResearchRabbit, Jenni) are
kept because:
- Consensus gives an AI synthesis overview that OpenAlex does not
- Scite's Smart Citations (supporting vs contrasting) are unique — CrossRef only counts
- ResearchRabbit has visual cluster maps that OpenAlex API does not
- SciSpace and Jenni provide AI-assisted workflows on top of raw papers

Use the free API skills for the research data layer. Use the platform skills for the
unique features that have no free equivalent.

## Recommended Pipeline (no accounts needed)

```
1. thesis-openalex-search       → find evidence papers
2. thesis-crossref-validate     → check citation counts + retraction
3. thesis-openalex-expand       → expand literature from kept papers
4. thesis-paper-explain (Claude) → explain papers from abstracts
5. thesis-section-draft (Claude) → draft thesis sections from evidence cards
```

Then upgrade individual steps with platform skills if you have accounts:
- Replace step 1 with `thesis-consensus-search` for AI synthesis
- Replace step 2 with `thesis-scite-validate` for Smart Citations
- Replace step 3 with `thesis-researchrabbit-expand` for visual maps

## Working in Codex and Gemini CLI

These agents do not have Chrome MCP. Use Tier 1 (API scripts) or Tier 2 (Playwright scripts).

Codex example prompt:
```
Use thesis-openalex-search to find evidence for this question.
Run: python scripts/api/openalex_search.py "your question" --email your@email.com
Parse the JSON output and show me the top 5 papers with decisions.
```

Gemini CLI example prompt:
```
Run python scripts/api/openalex_search.py "spaced repetition retention adult learners"
Then run python scripts/api/crossref_validate.py for each DOI in the results.
Summarize the evidence and flag any papers with risk_level high.
```
