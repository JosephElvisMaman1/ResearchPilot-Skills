# BrowserAct Validation Log

Validation date: 2026-06-17

Local BrowserAct version:

```powershell
browser-act 0.1.30
```

Configured browsers:

| Browser | Type | Result |
| --- | --- | --- |
| `thesis-research` | `chrome` | Primary browser. Created from local Chrome profile. Real browsing works. |
| `thesis-research-direct` | `chrome-direct` | Reserve browser. Created successfully, but opening handshake timed out on this machine. Keep as fallback to retry after Chrome/CDP troubleshooting. |

The primary browser was validated in this order:

```text
Consensus -> SciSpace -> Scite -> ResearchRabbit -> Jenni -> router
```

## Consensus

Skill: `thesis-consensus-search`

Query:

```text
altitude correction hemoglobin anemia Puno Peru
```

Result: pass.

Consensus loaded in headed mode and returned a real results page:

```text
https://consensus.app/search/altitude-correction-hemoglobin-anemia-puno-peru/WnMgVfHoQQi5zRS5RVzibA/
```

Observed output:

- 20 papers in the result set.
- Synthesis heading: "Altitude correction of hemoglobin for anemia in Puno, Peru: what current research shows".
- Key finding: in preschoolers in Puno, anemia prevalence changes from about 5 percent unadjusted to about 66 percent after altitude correction, while iron deficiency anemia is rare when iron biomarkers are used.
- Strong seed paper: "Is the prevalence of anemia in children living at high altitudes real? An observational study in Peru" by Choque-Quispe et al., 2020.
- Additional visible papers included Baquerizo-Sedano 2025, Choque-Quispe 2019, Ocas-Cordova 2018, Gonzales 2020, Accinelli 2020, Alarcon-Yaquetto 2022, and Vasquez-Velasquez 2024.

## SciSpace

Skill: `thesis-scispace-explain`

Result: blocked by account prompt.

The SciSpace homepage loaded. A search attempt returned to the homepage and
showed a sign-up/login dialog. Per skill rules, stop here until the user logs in
or confirms how to proceed.

Next validation step:

```powershell
browser-act --session thesis-scispace remote-assist --objective "User logs in to SciSpace for thesis paper explanation validation."
```

## Scite

Skill: `thesis-scite-validate`

Seed paper:

```text
Is the prevalence of anemia in children living at high altitudes real? An observational study in Peru
```

Result: partial pass.

Scite loaded, accepted the query, and opened:

```text
https://scite.ai/assistant
```

Observed output:

- Scite generated a cited-answer flow based on 25 sources.
- The visible public response began a synthesis of altitude, hemoglobin, and anemia evidence.
- Full response and all consulted publications were blocked behind "Start free trial" / "Sign In".

Do not invent supporting, contrasting, or mentioning counts unless they are
visible in Scite. Mark citation counts unavailable until login/trial access is
provided.

## ResearchRabbit

Skill: `thesis-researchrabbit-expand`

Result: blocked by login.

The public site loaded. After accepting cookies and clicking "Jump in",
ResearchRabbit opened:

```text
https://app.researchrabbit.ai/
```

The app showed a sign-in/sign-up screen. Per skill rules, stop before creating
collections, adding papers, or changing a user library.

## Jenni

Skill: `thesis-jenni-draft`

Result: blocked by registration/login.

The public Jenni page loaded. Clicking "Start writing" opened:

```text
https://app.jenni.ai/register
```

The page requested name, email, and password or Google login. Per skill rules,
stop before sending private thesis text or creating drafts in the user account.

## Router

Skill: `thesis-research-router`

Result: pass as orchestration plan.

For the test topic, the router should choose:

1. `thesis-consensus-search` for the evidence search.
2. `thesis-scite-validate` for citation context on kept papers.
3. `thesis-scispace-explain` for deeper paper explanations after login.
4. `thesis-researchrabbit-expand` after at least one seed paper is accepted and the user is logged in.
5. `thesis-jenni-draft` only after accepted evidence cards exist and the user confirms what text can be sent to Jenni.

## Safe Evidence Card From Live Test

```json
{
  "query": "altitude correction hemoglobin anemia Puno Peru",
  "platform": "Consensus",
  "papers": [
    {
      "title": "Is the prevalence of anemia in children living at high altitudes real? An observational study in Peru",
      "authors": ["B. M. Choque-Quispe", "et al."],
      "year": 2020,
      "doi": null,
      "url": null,
      "claims": [
        "Altitude-adjusted hemoglobin can greatly increase estimated anemia prevalence in Puno children.",
        "Corrected anemia may not align with iron biomarker evidence."
      ],
      "methods": ["observational study"],
      "limitations": [
        "DOI and full citation details still need verification outside the visible Consensus snippet.",
        "Scite citation-support counts were not visible without trial/login."
      ],
      "decision": "keep",
      "notes": "Strong seed paper for the thesis topic on altitude correction and anemia classification in Puno."
    }
  ],
  "gaps": [
    "Verify DOI and full citation.",
    "Validate supporting, contrasting, and mentioning counts in Scite after login.",
    "Use SciSpace after login to extract sample, variables, and limitations."
  ]
}
```
