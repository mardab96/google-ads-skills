# Changelog

All notable changes to this pack are documented here. Format follows Keep a
Changelog, loosely.

## [2.3.1] - 2026-12-24

### Fixed
- `scripts/anomaly_scan.py` and `scripts/spike_decompose.py` no longer guess when clicks have a dot between thousands, such as `1.234`. They mark the clicks as missing and give no result for them. Before, they read 1.234 clicks instead of 1234. Export your file without the dot.

## [2.3.0] - 2026-10-12

Refresh.

### Fixed
- `scripts/anomaly_scan.py`: a flat baseline (SD 0) now prints `undefined (SD 0)` instead of a z-score; blank cells are counted as missing, not as zero.
- 2026-12-24: `scripts/anomaly_scan.py` and `scripts/spike_decompose.py` leave out the totals row of a Google Ads download, such as `Total: Campaigns`, and say so. Before, it was counted as one more campaign.
- 2026-12-24: both scripts read numbers written with Arabic decimal, grouping and percent marks. Contributed by @mlubbad in pull request 1.
- 2026-12-24: both scripts treat a decimal comma, such as `1.234,56` or `12,50`, as a missing value. Before, the comma was dropped and the amount came out wrong. Export with a decimal point.
- `scripts/spike_decompose.py`: the counterfactual CPA used the wrong base; mix and rate effects now add up to the observed change.
- `roas-forecast-scenarios`: scenario arithmetic recomputed ($166,240 on $50,000 spend, about 3.3x).
- AI Max dates corrected in the README and 15 skills.

### Changed
- `search-terms-hygiene` and `cpa-spike-diagnosis` rewritten with data and mature-lag safeguards. Exact-limit rules now state their minimum volume.
- One home per threshold, tagged `[heuristic]` or `[platform guidance]`: 1.5 to 2.0x floor in `wasted-spend-finder`, 10 percentage points in `impression-share-gap-finder`, 5% in `quality-score-analysis`. Other skills cite the home.
- All 20 worked examples are labelled as illustrative made-up accounts.
- README: install block no longer copies `AGENTS.md`, `selftest.py` or `validate-skills.py` into `~/.claude/skills`; added a "Check the pack and its helpers" section; paste note for skills that cite `references/` or `scripts/`.

### Added
- `scripts/selftest.py`: 14 checks on `anomaly_scan.py` and `spike_decompose.py` (flat baseline, blank cells, pure mix shift).

### Included
- The 2.2.1 fix below, carried over on 2026-12-23.

## [2.2.1] - 2026-12-23

### Fixed
- What Google says about the Learning status, checked against
  [its help page](https://support.google.com/google-ads/answer/13020501).
  Budget and target changes do not trigger it. A new or reactivated bid
  strategy, moving campaigns, ad groups or keywords, or a significant change to
  the conversion goals can. It never lasts more than 7 days. Fixed in the
  scaling, bidding, account structure and Performance Max skills.
- The 14-day waits in the bidding and Performance Max examples are now named as
  our own rule of thumb. The values are unchanged.

## [2.2.0] - 2026-08-03

### Added
- `Decision rules` with unit-carrying thresholds in the five diagnostic skills
  that lacked them (anomaly detection, PMax diagnosis, conversion tracking
  audit, RSA review) and a mandatory `Verification pass` in the RSA generator
  (character recount, non-English length budgets, missing-input paths).
- `Route to next` and `Data gaps` sections in all skills - the routing graph is
  now bidirectional instead of v2-only.
- Load-bearing numbers promoted from Practical examples into the rules they
  belonged to: bidding volume floors and target-tightness, structure
  consolidation floors and migration mechanics, negation evidence floors with
  n-gram grouping, scaling cadence, waste expected-conversions formula.
- Method lines where judgment was previously unstated: weekly digest variance
  band, ROAS forecast band derivation, landing page default weight sets,
  quality score blank-components path, impression-share and auction-insights
  floored-value caveats, offline conversions enhanced-conversions fallback,
  shopping feed blocking threshold.
- 2026 platform context (AI Max auto-upgrade, call-only deprecation) in the
  skills most exposed: anomaly detection, PMax, both RSA skills, scaling.
- Deterministic helpers in `scripts/`: `anomaly_scan.py` (baselines, z-scores,
  severity tiers per campaign) and `spike_decompose.py` (CPC-vs-CVR split plus
  the mix-shift test at baseline spend weights). Both distinguish "read fine
  but empty" from "could not read".
- `scripts/validate-skills.py`: asserts the full section skeleton, the
  threshold-adjustment guardrail, and that every cited relative path resolves.
  Seen red before shipping (it caught seven real gaps on its first run).
- Threshold-adjustment guardrail backfilled to every skill, making the README's
  consistency claim true for the whole pack.

### Fixed
- Install command copies `scripts/` so helper paths cited by skills resolve.

## [2.1.0] - 2026-08-03

### Added
- MIT `LICENSE` (the pack was described as open source; now it formally is).
- `AGENTS.md` with durable guidance on how the pack behaves and composes.
- This changelog.

## [2.0.0] - 2026-07-22

### Added
- 10 new skills, doubling the pack to 20: entry-point account triage,
  Shopping feed QA, offline conversion import audit, Quality Score analysis,
  impression share gap finder, CPA spike diagnosis, landing page match
  scorer, competitor auction insights benchmark, ROAS forecast scenarios,
  and a weekly operator digest. The original 10 kept their names.

## [1.0.0] - 2026-05-06

### Added
- Initial public release: 10 Google Ads diagnostic skills.
