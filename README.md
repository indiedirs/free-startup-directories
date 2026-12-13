# Free Live-Verified Startup Directories (50 Indexable Picks)

A public, machine-readable dataset of **50 live-verified, Google-indexable startup directories** maintained by **[IndieDirs (indiedirs.com)](https://indiedirs.com/)**.

Every directory in `directories.csv` and `directories.json` was verified without login to confirm the listing page is publicly reachable and Google-indexable without a `noindex` directive.

- **Snapshot audited:** `2026-12-11`
- **Public sample size:** `50` directories (`42` observed standard links without `rel="nofollow"`, `44` no-login to submit, `41` no-CAPTCHA on submission)
- **License:** MIT (use freely in launch checklists, spreadsheets, or coding-agent workflows)

## Audit Funnel: 7,340 Candidates to 1,604 Vetted Directories (and 100 Live-Verified Indexable)

Most startup directory spreadsheets accumulate dead domains, paywalled listings, and `noindex` profile pages. Before publishing this snapshot on [indiedirs.com](https://indiedirs.com/), IndieDirs ran a structured audit across **7,340** raw directory candidates:

| Audit stage | Count | What it means |
|---|---:|---|
| Raw candidates audited | 7,340 | Public startup, SaaS, and AI tool directories examined |
| Rejected dead / spam / paywalled | 5,382 | Broken domains, spam portals, or paywall-only sites |
| Excluded non-English / regional / unverified | 354 | Non-English portals, regional-only sites, paid-only or unverified entries |
| Vetted international directories | 1,604 | Pool A (117 live without login; 100 indexable) + Pool B (301 submitted) + Pool C (1186 audited) |
| **Free public sample in this repo** | **50** | Live-verified, indexable directories exported as CSV and JSON |

## Files and Field Reference

- `directories.csv`: Clean UTF-8 CSV ready for Excel, Google Sheets, Notion, or Python scripts.
- `directories.json`: Structured JSON array with metadata and per-directory verification fields.

| Field | Type | Description |
|---|---|---|
| `domain`, `submitUrl` | string | Directory hostname and direct submission URL |
| `kind` | string | Directory category (`directory`, `web2`, `profile`, etc.) |
| `needsLogin`, `hasCaptcha` | boolean | Whether submission requires account login or CAPTCHA |
| `rel`, `isDofollow` | string / boolean | Link attribute observed on `lastVerified` (`true` when standard link without `rel="nofollow"`) |
| `indexable` | boolean | Verified without login as publicly reachable with no `noindex` directive |
| `verifiedVia`, `lastVerified` | string | Verification method (`http` or `browser`) and ISO date (`YYYY-MM-DD`) |

## Sample Preview (First 20 of 50)

| Directory | Type | Observed `rel` | Access | Verified | Submit URL |
|---|---|---|---|---|---|
| `aiindigo.com` | directory | `dofollow` | no login | 2026-11-19 | https://aiindigo.com/submit |
| `aimyflow.com` | directory | `dofollow` | no login | 2026-11-20 | https://aimyflow.com/en/submit |
| `develif.com` | directory | `dofollow` | no login | 2026-12-11 | https://develif.com/add |
| `dnacore.ai` | directory | `dofollow` | no login | 2026-12-09 | https://dnacore.ai/submit-guide |
| `founderhood.app` | directory | `dofollow` | no login | 2026-12-06 | https://founderhood.app/submit |
| `llmscentral.com` | directory | `dofollow` | no login | 2026-12-07 | https://llmscentral.com/submit |
| `maarket.ai` | directory | `dofollow` | no login | 2026-12-09 | https://maarket.ai/submit |
| `makeroo.app` | directory | `dofollow` | no login | 2026-12-08 | https://makeroo.app/submit |
| `nothumansearch.ai` | directory | `dofollow` | no login | 2026-12-10 | https://nothumansearch.ai/score |
| `openupvote.com` | directory | `dofollow` | no login | 2026-12-05 | https://openupvote.com/auth/login |
| `saashub.com` | directory | `dofollow+nofollow` | no login | 2026-12-05 | https://saashub.com |
| `seodatapulse.com` | directory | `dofollow` | no login | 2026-12-09 | https://seodatapulse.com/submit |
| `smartbiztools.io` | directory | `dofollow` | no login | 2026-12-11 | https://smartbiztools.io/submit-tool/ |
| `strategic-flow-audit.replit.app` | directory | `dofollow` | no login | 2026-12-06 | https://strategic-flow-audit.replit.app/directory |
| `technicalqa.com` | directory | `dofollow` | no login | 2026-12-08 | https://technicalqa.com/qualitysignals/submit-app |
| `thefreetoolsdirectory.com` | directory | `dofollow` | no login | 2026-11-20 | https://thefreetoolsdirectory.com/submit |
| `thehackstack.com` | directory | `dofollow` | no login | 2026-12-10 | https://thehackstack.com/ |
| `viesearch.com` | directory | `dofollow` | no login | 2026-11-12 | https://viesearch.com |
| `99bookmarking.com` | web2 | `dofollow` | no login | 2026-12-09 | https://99bookmarking.com/submit |
| `bio.site` | profile | `dofollow` | no login | 2026-12-08 | https://bio.site |

See all 50 entries in [`directories.csv`](./directories.csv), [`directories.json`](./directories.json), or filter interactively without signup at [indiedirs.com](https://indiedirs.com/).

## Verification Rules and Honest Limits

- **No dofollow guarantees:** Directory owners control their own HTML attributes. `rel` reflects the attribute observed on `lastVerified`, not a permanent promise.
- **No CAPTCHA bypass:** Directories that require login or CAPTCHA are flagged explicitly so founders and coding agents can handle them manually.
- **Need more than 50 directories?** Compare DIY agent kits, open-source lists, and done-for-you submission services at [indiedirs.com/compare](https://indiedirs.com/compare), or inspect a sample verification report at [indiedirs.com/report/demo](https://indiedirs.com/report/demo).
  - **IndieDirs Launch Kit ($79 for 3-month updates / $129 for 12-month updates):** Local-first dataset of 1,604 vetted international directories, 185 cleaned English JSON form recipes, a standalone Python 3.11 verifier, and `SKILL.md` for Claude Code, Cursor, and Codex.
  - **IndieDirs Done-For-You Verified Launch ($249 one-time, or $170 upgrade for Kit buyers):** White-hat submissions delivering at least 30 publicly accessible, indexable directory listings within 60 days, backed by a pro-rata refund of 1/30th of the DFY fee per undelivered listing below 30 (capped at 100%).
