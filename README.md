# Free Startup Directories & Listing Verifier (50 Publicly Indexable Picks)

A standalone MIT repository providing **50 live-verified startup and launch directories** (`directories.json` and `directories.csv`), a zero-dependency **Python 3.11+ unauthenticated listing verifier** (`scripts/verify_listing.py`), and a portable **Agent Skill** (`skills/startup-directory-launch/SKILL.md`) for Claude Code, Cursor, and Codex.

Everything in this repository runs locally with zero signup, zero payment, and zero external API keys.

- **Snapshot audited:** `2026-12-21` (per-directory `lastVerified` dates span `2026-11-20 to 2026-12-21`)
- **Public sample size:** `50` dedicated startup and launch directories (`31` observed standard links without `rel="nofollow"`, `33` no-login to submit, `42` no-CAPTCHA on submission, `30` direct-submit with neither login nor CAPTCHA)
- **License:** MIT

## Quick Start

### Install as an Agent Skill

```bash
npx skills add indiedirs/free-startup-directories
```

Or clone directly into your local skills folder:

```bash
git clone https://github.com/indiedirs/free-startup-directories.git
cp -r free-startup-directories/skills/startup-directory-launch ~/.claude/skills/startup-directory-launch
```

`skills/startup-directory-launch/` is self-contained (bundles its own `assets/directories.json`, `assets/directories.csv`, and `scripts/verify_listing.py` byte-for-byte identical to the repository root copies).

### Verify Published Listing URLs (Python 3.11+, Zero Dependencies)

Check whether a directory listing page returns HTTP 200 without cookies, still links back to your domain in raw HTML, avoids login-wall redirects, and carries no `noindex` or `none` directive in `<meta name="robots|googlebot">` or `X-Robots-Tag`:

```bash
python scripts/verify_listing.py --target yourproduct.com --url https://directory.example/tool/yourproduct --json
```

Batch check from a file (one URL per line, `#` comments ignored):

```bash
python scripts/verify_listing.py --target yourproduct.com --urls-file listings.txt --json
```

Sample JSON output (selected key fields):

```json
[
  {
    "url": "https://directory.example/tool/yourproduct",
    "final_url": "https://directory.example/tool/yourproduct",
    "redirected": false,
    "http_status": 200,
    "status_category": "ok",
    "truncated": false,
    "login_walled": false,
    "target_link_found": true,
    "matched_link_count": 1,
    "observed_rel": "dofollow",
    "all_links_dofollow": true,
    "matched_rels": ["dofollow"],
    "page_nofollow": false,
    "noindex_detected": false,
    "live": true,
    "indexable": true
  }
]
```

Exit codes: `0` = all checked URLs are live and publicly indexable (no `noindex`/`none` directive); `2` = one or more URLs failed, were blocked, or lacked an indexable link; `1` = invalid CLI arguments.

## Audit Funnel (7,738 Candidates to 1,473 Vetted Listing Sites)

Most startup directory spreadsheets accumulate dead domains, login walls, and `noindex` profile pages. Before generating the `2026-12-21` snapshot, IndieDirs audited **7,738** raw candidates:

| Audit stage | Count | What it means |
|---|---:|---|
| Raw candidates audited | 7,738 | Public startup, SaaS, AI, and web listing candidates examined |
| Rejected in editorial / quality review | 5,609 | Dead domains, spam portals, off-topic/non-directory sites, or broken/unreachable pages |
| Excluded non-English / regional / unverified | 656 | Non-English portals, regional-only sites, paid-only listings, or unverified entries |
| Vetted international listing sites | 1,473 | Pool A (143 live without login; 125 publicly indexable; 67 dedicated startup/launch directories) + Pool B (408 submitted) + Pool C (922 audited) |
| **Free public sample in this repo** | **50** | Dedicated live-verified startup and launch directories exported as CSV and JSON |

## Repository Files and Field Reference

- `directories.csv` and `directories.json`: Clean UTF-8 dataset of all 50 public directories.
- `scripts/verify_listing.py`: Standalone Python 3.11+ unauthenticated HTTP/HTML verifier.
- `skills/startup-directory-launch/`: Self-contained Agent Skill (`SKILL.md`, `assets/`, `scripts/`).

| Field | Type | Description |
|---|---|---|
| `domain`, `name` | string | Directory hostname and display name |
| `kind` | string | Entry type (`directory` or `launch`; web2, profile, and bookmarking sites are excluded) |
| `tier` | string | Observed submission path friction (`direct` for open form, `login` for account required, `human` for manual/CAPTCHA review) |
| `submitUrl`, `urlKind` | string | Submission entry URL and classification (`direct_submit`, `login_gate`, or `homepage`) |
| `needsLogin`, `hasCaptcha` | boolean | Whether submission requires account login or CAPTCHA |
| `rel`, `isDofollow` | string / boolean | Link attribute observed on `lastVerified` (`isDofollow` is `true` only when `rel` is strictly `"dofollow"`) |
| `indexable` | boolean | Verified without login on `lastVerified` as publicly reachable with no `noindex` or `none` directive |
| `verifiedVia`, `lastVerified` | string | Verification method (`http` or `browser`) and ISO date (`YYYY-MM-DD`) |

## Sample Preview (First 20 of 50)

| Directory | Type | Observed `rel` | Access | Verified | Submit URL |
|---|---|---|---|---|---|
| `aibeat.dev` | directory | `dofollow` | no login | 2026-12-20 | https://www.aibeat.dev/submit |
| `aimyflow.com` | directory | `dofollow` | no login | 2026-11-20 | https://aimyflow.com/en/submit |
| `develif.com` | directory | `dofollow` | no login | 2026-12-17 | https://develif.com/add |
| `directory.websdocs.com` | directory | `dofollow` | no login | 2026-12-17 | https://directory.websdocs.com/submit |
| `founderdeck.xyz` | directory | `dofollow` | no login | 2026-12-20 | https://founderdeck.xyz/submit |
| `founderhood.app` | directory | `dofollow` | no login | 2026-12-14 | https://founderhood.app/submit |
| `indieraiders.com` | directory | `dofollow` | no login | 2026-12-19 | https://indieraiders.com/submit |
| `llmscentral.com` | directory | `dofollow` | no login | 2026-12-07 | https://llmscentral.com/submit |
| `saaskr.com` | directory | `dofollow` | no login | 2026-12-16 | https://saaskr.com/submit |
| `seodatapulse.com` | directory | `dofollow` | no login | 2026-12-09 | https://seodatapulse.com/submit |
| `smartbiztools.io` | directory | `dofollow` | no login | 2026-12-11 | https://smartbiztools.io/submit-tool/ |
| `thefreetoolsdirectory.com` | directory | `dofollow` | no login | 2026-11-20 | https://thefreetoolsdirectory.com/submit |
| `vaultrai.com` | directory | `dofollow` | no login | 2026-12-17 | https://vaultrai.com/submit-tool/ |
| `whatbuyersask.com` | directory | `dofollow` | no login | 2026-12-17 | https://whatbuyersask.com/directory/list-product |
| `get-seen.live` | launch | `dofollow` | no login | 2026-12-19 | https://get-seen.live/submit |
| `aiatlasdictionary.com` | directory | `dofollow` | login | 2026-12-14 | https://aiatlasdictionary.com/submit-tool |
| `claudeai.directory` | directory | `dofollow` | login | 2026-12-19 | https://www.claudeai.directory/launches/submit |
| `saaslist.io` | directory | `dofollow` | login | 2026-12-19 | https://www.saaslist.io/products/new |
| `technicalqa.com` | directory | `dofollow` | login | 2026-12-08 | https://technicalqa.com/qualitysignals/submit-app |
| `agman.app` | launch | `dofollow` | login | 2026-12-17 | https://www.agman.app/submit |

See all 50 entries in [`directories.csv`](./directories.csv) and [`directories.json`](./directories.json).

## Verification Rules and Honest Limits

- **No search-engine indexing guarantees:** `indexable: true` and `verify_listing.py` confirm only that a listing page is publicly reachable without login, links to your domain in raw HTML, and does not declare `noindex` or `none`. They never confirm that Google has indexed a URL, and `verify_listing.py` does not evaluate `robots.txt`, `rel="canonical"`, or JavaScript-only rendering.
- **No permanent `dofollow` guarantees:** Directory owners can change HTML link attributes, add `noindex`, or go offline at any time after `lastVerified`. Re-verify live URLs periodically; small sites occasionally experience temporary downtime (for example, `digitaldany.com` returned HTTP 500 during the `2026-12-29` freshness probe).
- **No CAPTCHA bypass:** Directories that require login or CAPTCHA are flagged explicitly so founders can complete those steps manually.

## Maintained by IndieDirs

This repository is completely standalone under the MIT license and requires no signup or payment. An interactive browser filter for this same 50-directory public snapshot is available at [indiedirs.com](https://indiedirs.com/).
