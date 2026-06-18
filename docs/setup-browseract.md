# BrowserAct Setup

BrowserAct is the browser automation layer used by these skills.

## Install

```powershell
uv tool install browser-act-cli --python 3.12
browser-act get-skills core --skill-version 2.0.2
```

`BROWSERACT_API_KEY` is optional for normal Chrome-based local workflows. It is
required for BrowserAct stealth browsers and managed proxy features.

## Recommended Browsers

For persistent thesis workflows, create a browser that can reuse your academic
logins. BrowserAct profiles live in BrowserAct's local data directory, not in
this repository.

Primary browser:

```powershell
browser-act browser list-profiles
browser-act browser create --name "thesis-research" --type chrome --desc "Persistent browser for thesis research across academic tools" --source-profile <PROFILE_ID> --confirm-before-use
```

Reserve browser:

```powershell
browser-act browser create --type chrome-direct --name "thesis-research-direct" --desc "Reserve direct Chrome browser for thesis platform validation" --confirm-before-use
```

Notes:

- `chrome` imports what it can from a local Chrome profile and then runs in an isolated BrowserAct profile.
- `chrome-direct` controls the user's real running Chrome through CDP. It is useful when profile import does not carry cookies or enterprise login state.
- On some machines, `chrome-direct` can fail with an opening-handshake timeout. If that happens, keep the primary `chrome` browser as the stable path and use `remote-assist` for manual login.
- Browser creation requires explicit user confirmation. Do not create, delete, or import browser profiles silently.

## Basic Use

```powershell
browser-act browser list
browser-act --session thesis browser open <BROWSER_ID> https://consensus.app
browser-act --session thesis state
browser-act --session thesis wait stable
browser-act --session thesis get markdown
```

## Platform Sessions

Use one stable session name per platform:

```powershell
browser-act --session thesis-consensus browser open <BROWSER_ID> https://consensus.app --headed
browser-act --session thesis-scispace browser open <BROWSER_ID> https://scispace.com --headed
browser-act --session thesis-scite browser open <BROWSER_ID> https://scite.ai --headed
browser-act --session thesis-rabbit browser open <BROWSER_ID> https://www.researchrabbit.ai --headed
browser-act --session thesis-jenni browser open <BROWSER_ID> https://jenni.ai --headed
```

Expected first-run behavior:

- Consensus can return public search results without login, though Cloudflare may require headed mode.
- SciSpace may show a sign-up/login modal before running paper workflows.
- Scite can answer a limited public query, but may require a free trial or login for complete responses and full citation context.
- ResearchRabbit reaches the app, then requires login before literature maps and collections.
- Jenni reaches registration/login before the writing workspace.

## Human Login

When a site needs credentials, OAuth, CAPTCHA, 2FA, file upload, account changes,
or private thesis text, pause and ask the user. For manual browser operation,
use BrowserAct remote assist:

```powershell
browser-act --session thesis-scispace remote-assist --objective "User logs in to SciSpace for thesis skill validation; do not change account settings or start paid actions."
```

After sending a remote-assist link, wait for the user to reply before issuing
more BrowserAct commands in that session.

## Security Rules

- Do not commit cookies, API keys, browser profiles, screenshots with private data, or exported paid content.
- Treat screenshots, HAR files, BrowserAct logs, and page exports as private when they come from live research sessions.
- Ask before login, CAPTCHA, file upload, form submission, purchase, or account changes.
- Prefer BrowserAct Skill Forge for reusable workflows instead of one-off scripts.

See [BrowserAct validation log](browseract-validation-log.md) for the real-site
test order used for this suite.
