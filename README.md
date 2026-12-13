# Free Live-Verified Startup Directories (50 Indexable Picks)

A public, machine-readable dataset of **50 live-verified, Google-indexable startup directories** maintained by **[IndieDirs (indiedirs.com)](https://indiedirs.com/)**.

Every directory in `directories.csv` and `directories.json` was verified without login to confirm the listing page is publicly reachable and Google-indexable without a `noindex` directive.

- **Snapshot audited:** `2026-12-13`
- **Public sample size:** `50` directories (`19` observed standard links without `rel="nofollow"`, `41` no-login to submit, `41` no-CAPTCHA on submission)
- **License:** MIT (use freely in launch checklists, spreadsheets, or coding-agent workflows)

## Audit Funnel: 7,352 Candidates to 1,513 Vetted Listing Sites (and 97 Live-Verified Indexable)

Most startup directory spreadsheets accumulate dead domains, paywalled listings, and `noindex` profile pages. Before publishing this snapshot on [indiedirs.com](https://indiedirs.com/), IndieDirs ran a structured audit across **7,352** raw candidates:

| Audit stage | Count | What it means |
|---|---:|---|
| Raw candidates audited | 7,352 | Public startup, SaaS, AI, and web listing candidates examined |
| Rejected in editorial / quality review | 5,403 | Dead domains, spam portals, off-topic/non-directory sites, or paywall-only sites |
| Excluded non-English / regional / unverified | 436 | Non-English portals, regional-only sites, paid-only or unverified entries |
| Vetted international listing sites | 1,513 | Pool A (115 live without login; 97 indexable; 50 dedicated startup/launch directories) + Pool B (301 submitted) + Pool C (1097 audited) |
| **Free public sample in this repo** | **50** | Dedicated live-verified, indexable startup and launch directories exported as CSV and JSON |

## Files and Field Reference

- `directories.csv`: Clean UTF-8 CSV ready for Excel, Google Sheets, Notion, or Python scripts.
- `directories.json`: Structured JSON array with metadata and per-directory verification fields.

| Field | Type | Description |
|---|---|---|
| `domain`, `submitUrl`, `urlKind` | string | Hostname, entry URL, and whether it is `direct_submit`, `login_gate`, or `homepage` |
| `kind` | string | Entry type (`directory` or `launch` — web2/profile/bookmarking sites are excluded from this public sample) |
| `needsLogin`, `hasCaptcha` | boolean | Whether submission requires account login or CAPTCHA (enforced against `tier` and URL auth paths) |
| `rel`, `isDofollow` | string / boolean | Link attribute observed on `lastVerified` (`true` only when `rel` is strictly `"dofollow"`) |
| `indexable` | boolean | Verified without login as publicly reachable with no `noindex` directive |
| `verifiedVia`, `lastVerified` | string | Verification method (`http` or `browser`) and ISO date (`YYYY-MM-DD`) |

## Sample Preview (First 20 of 50)

| Directory | Type | Observed `rel` | Access | Verified | Submit URL |
|---|---|---|---|---|---|
| `aibeat.dev` | directory | `dofollow` | no login | 2026-12-13 | https://www.aibeat.dev/submit |
| `aiindigo.com` | directory | `dofollow` | no login | 2026-11-19 | https://aiindigo.com/submit |
| `aimyflow.com` | directory | `dofollow` | no login | 2026-11-20 | https://aimyflow.com/en/submit |
| `develif.com` | directory | `dofollow` | no login | 2026-12-11 | https://develif.com/add |
| `founderhood.app` | directory | `dofollow` | no login | 2026-12-06 | https://founderhood.app/submit |
| `llmscentral.com` | directory | `dofollow` | no login | 2026-12-07 | https://llmscentral.com/submit |
| `makeroo.app` | directory | `dofollow` | no login | 2026-12-08 | https://makeroo.app/submit |
| `seodatapulse.com` | directory | `dofollow` | no login | 2026-12-09 | https://seodatapulse.com/submit |
| `smartbiztools.io` | directory | `dofollow` | no login | 2026-12-11 | https://smartbiztools.io/submit-tool/ |
| `technicalqa.com` | directory | `dofollow` | no login | 2026-12-08 | https://technicalqa.com/qualitysignals/submit-app |
| `thefreetoolsdirectory.com` | directory | `dofollow` | no login | 2026-11-20 | https://thefreetoolsdirectory.com/submit |
| `get-seen.live` | launch | `dofollow` | no login | 2026-12-13 | https://get-seen.live/submit |
| `junkstartups.com` | launch | `dofollow` | no login | 2026-12-09 | https://junkstartups.com/submit |
| `maarket.ai` | directory | `dofollow` | login | 2026-12-09 | https://maarket.ai/submit |
| `thehackstack.com` | directory | `dofollow` | login | 2026-12-10 | https://thehackstack.com/add-product |
| `viesearch.com` | directory | `dofollow` | login | 2026-12-13 | https://viesearch.com/submit |
| `pricetrack.dev` | directory | `dofollow` | no login, captcha | 2026-12-08 | https://pricetrack.dev/submit |
| `toplistly.com` | launch | `dofollow` | no login, captcha | 2026-12-13 | https://toplistly.com/submit |
| `openupvote.com` | directory | `dofollow` | login | 2026-12-05 | https://openupvote.com/auth/login |
| `aat.ee` | directory | `nofollow` | no login | 2026-12-05 | https://aat.ee/projects/submit |

See all 50 entries in [`directories.csv`](./directories.csv), [`directories.json`](./directories.json), or filter interactively without signup at [indiedirs.com](https://indiedirs.com/).

## Verification Rules and Honest Limits

- **No dofollow guarantees:** Directory owners control their own HTML attributes. `rel` reflects the attribute observed on `lastVerified`, not a permanent promise.
- **No CAPTCHA bypass:** Directories that require login or CAPTCHA are flagged explicitly so founders and coding agents can handle them manually.
- **Need more than 50 directories?** Compare DIY agent kits, open-source lists, and done-for-you submission services at [indiedirs.com/compare](https://indiedirs.com/compare), or inspect a sample verification report at [indiedirs.com/report/demo](https://indiedirs.com/report/demo).
  - **IndieDirs Launch Kit ($79 for 3-month updates / $129 for 12-month updates):** Local-first dataset of 1,513 vetted international listing sites, 196 cleaned English JSON form recipes, a standalone Python 3.11 verifier, and `SKILL.md` for Claude Code, Cursor, and Codex.
  - **IndieDirs Done-For-You Verified Launch ($249 one-time, or $170 upgrade for Kit buyers):** White-hat submissions delivering at least 30 publicly accessible, indexable directory listings within 60 days, backed by a pro-rata refund of 1/30th of the DFY fee per undelivered listing below 30 (capped at 100%).
