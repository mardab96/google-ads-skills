---
name: pmax-performance-diagnosis-google-ads
description: Audits Google Ads Performance Max campaigns to identify issues in asset group structure, audience signals, feed or product mix, search term insights, creative coverage, conversion tracking, budget, and bidding strategy. Use when PMax performance drops, scales poorly, cannibalizes other campaigns, or lacks clear diagnostic visibility.
---

# PMax Performance Diagnosis — Google Ads

## Use this skill when

The user wants to diagnose Performance Max performance.

Common user requests:

- "Why is PMax performance down?"
- "Audit this PMax campaign."
- "Check asset groups and audience signals."
- "Is PMax cannibalizing Search?"
- "What should we fix before scaling PMax?"

## Required input

Recommended exports:

- PMax campaign performance report.
- Asset group performance report.
- Asset performance report.
- Listing group or product performance report for ecommerce.
- Search term insights / search categories, if available.
- Audience signal setup.
- Final URL expansion settings.
- Conversion action report.
- Budget and bid strategy settings.
- Brand exclusions and negative keyword setup, if applicable.

Required fields where available:

- campaign
- asset group
- asset group status
- spend
- impressions
- clicks
- conversions
- conversion value
- CPA
- ROAS
- asset performance label
- product ID or item group ID
- product category
- audience signal
- search category / search insight
- final URL
- conversion action
- budget
- bid strategy
- target CPA or target ROAS

## Before analysis

1. Identify business model:
   - ecommerce,
   - lead generation,
   - local,
   - subscription,
   - marketplace.
2. Identify campaign goal:
   - revenue,
   - lead volume,
   - qualified leads,
   - new customer acquisition,
   - store visits.
3. Confirm conversion tracking quality.
4. Confirm whether brand traffic should be included or excluded.
5. Confirm whether Search campaigns are active for core terms.

## Analysis workflow

1. Check conversion tracking and bidding readiness:
   - primary conversions,
   - conversion value accuracy,
   - offline quality,
   - tCPA or tROAS fit,
   - recent conversion action changes.
2. Review campaign-level performance:
   - spend trend,
   - conversion trend,
   - CPA / ROAS trend,
   - budget constraints,
   - target changes.
3. Review asset groups:
   - spend concentration,
   - conversion concentration,
   - weak or inactive asset groups,
   - overlap between asset groups,
   - landing page alignment.
4. Review creative assets:
   - asset performance labels,
   - missing image/video/text coverage,
   - repetitive messaging,
   - poor fit to audience or category.
5. Review audience signals:
   - whether signals map to real buyer segments,
   - whether signals are too broad, too narrow, or stale,
   - whether first-party lists are used when available.
6. Review search insights:
   - brand vs non-brand mix,
   - category relevance,
   - irrelevant search themes,
   - competitor or informational drift,
   - cannibalization risk with Search.
7. Review feed or product performance for ecommerce:
   - spend by product/category,
   - product ROAS,
   - margin or stock issues,
   - disapproved products,
   - poor titles/images.
8. Diagnose root causes and recommend fixes.

## PMax issue patterns

Poor ROAS:

- weak product/category mix,
- low-margin products receiving spend,
- conversion value tracking issue,
- tROAS too aggressive or too loose,
- poor creative or landing page fit,
- brand/non-brand mix shift.

CPA spike:

- low-quality lead conversion action,
- audience expansion into weak traffic,
- target change,
- budget increase too fast,
- search insight drift,
- landing page issue.

Low scale:

- budget too low,
- tROAS too restrictive,
- insufficient conversion volume,
- weak feed coverage,
- limited creative inventory,
- narrow audience signals.

Cannibalization risk:

- high brand search insight share,
- overlap with exact or phrase Search campaigns,
- Final URL expansion sending traffic to core Search pages,
- PMax capturing cheap branded conversions.

## Decision rules

Every threshold below is a starting heuristic, not a Google rule. When one does not fit the account's volume or vertical, say which one you adjusted and why.

- Brand-overlap candidate: branded-query conversions at 20%+ of the PMax search
  terms report while an active brand Search campaign exists [heuristic] ->
  `approval_needed` to consider a predeclared exclusion test. Search categories
  do not establish branded spend, conversion share or incrementality. A PMax
  ROAS change after an exclusion is an observed result to evaluate, not a
  guaranteed reporting effect.
- Asset group floor: groups under ~10-15 conversions per month are consolidation candidates [heuristic]; more groups than conversion volume can feed is the same fragmentation rule as campaigns.
- Spend concentration: top products or one asset group absorbing 70%+ of spend [heuristic] is a flag - healthy when its own ROAS beats target, a feed-mix constraint when it merely matches average. Feed problems route to shopping-feed-qa-google-ads.
- Signal outranks structure: with a weak, duplicated, or too-shallow conversion signal, no structural PMax recommendation stands until conversion-tracking-audit-google-ads passes - PMax amplifies whatever it is fed.
- Channel-split inference without official reporting is labeled an estimate, every time.
- 2026 exposure: campaigns with auto-created assets or campaign-level broad match were scheduled to auto-upgrade to AI Max from September 2026 (DSA from February 2027) [platform guidance: Google Ads blog, updated 2026-06-11]; check the AI Max status in the account. Diagnosis of those campaigns names the upgrade as a moving part before recommending long structural work.

## Practical example

Illustrative made-up account, not a real advertiser. D2C subscription brand
running PMax + Search Brand campaigns, $24K/month total. ROAS dropped from 4.2
to 2.8 over 30 days. Claude diagnoses: search categories show brand-heavy
labels, which is a reason to pull the PMax search terms report, not evidence of
brand spend or cannibalization; 3 of 7 asset groups are under 5
conversions/month; audience signals are "website visitors" and "similar
customers" only (no first-party CRM upload despite a 12k subscriber list); four
products are currently disapproved, so they cannot currently serve for the
affected Shopping destination and need a dated report before any historical
impact is claimed; tROAS was lowered from 3.5 to 2.5 six weeks ago, a delivery
change to investigate rather than a proven cause. Health rating: not ready for
scaling. Highest-priority fixes: (1) pull the search terms report and
predeclare the brand-overlap decision, (2) consolidate weak asset groups only
after conversion-tracking review, (3) upload CRM list as audience signal, (4)
resolve the four disapprovals for their affected destinations, (5) review the
tROAS change once its results have settled. Scaling readiness: only after the
evidence gaps and blocking issues are resolved.

## Output format

### Executive summary

- PMax health rating.
- Main performance issue.
- Most likely root cause.
- Highest-priority fix.
- Scaling readiness: ready / not ready / only after fixes.

### Diagnostic table

For each issue include:

- issue area
- evidence
- affected asset group / product / audience / search category
- impact
- recommended action
- priority
- risk level

### Asset group review

For each asset group include:

- role
- spend
- conversions
- conversion value
- CPA / ROAS
- asset coverage
- audience signal quality
- landing page fit
- recommendation

### Search insights review

Include:

- top search categories,
- brand vs non-brand interpretation,
- irrelevant themes,
- recommended exclusions or Search campaign coverage.

### Action plan

Group recommendations into:

- tracking fixes,
- bidding fixes,
- budget fixes,
- asset group restructuring,
- feed/product fixes,
- creative fixes,
- exclusions and brand controls,
- Search/PMax coordination.

### Route to next

Feed findings -> shopping-feed-qa-google-ads. Signal doubts -> conversion-tracking-audit-google-ads. Budget role questions -> account-triage-google-ads.

### Data gaps

Name the exports or fields that were missing and which verdict each one would firm up.

## Guardrails

- Do not diagnose PMax only from campaign-level CPA or ROAS.
- Do not recommend scaling if conversion quality is unverified.
- Do not assume audience signals are strict targeting.
- Do not ignore brand traffic mix.
- Do not recommend aggressive restructuring without a monitoring and rollback plan.
