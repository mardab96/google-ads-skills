---
name: search-terms-hygiene-google-ads
description: Reviews Google Ads search terms reports to identify irrelevant queries, non-converting patterns, broad match drift, and negative keyword opportunities. Use for a review every 3 days, CPA increases, broad or phrase match reviews, account audits, and onboarding handovers. A review sorts candidates; it never adds a negative on its own. Performance verdicts use the 60-90 day window with immature conversion-lag data removed, and a person approves every negative before it is applied.
---

# Search Terms Hygiene — Google Ads

## Use this skill when

The user wants to clean Google Ads search terms, find negative keywords, reduce irrelevant traffic, or diagnose broad match drift.

Common user requests:

- "Review this search terms report."
- "Find negative keywords."
- "Clean irrelevant traffic."
- "Broad match is drifting. What should we negate?"
- "CPA is rising and I suspect bad queries."

## Required input

Recommended date range: 60–90 days for performance evidence, plus the terms that appeared since the last review (every 3 days) for new relevance risks.

Required exports:

- Search terms report across all relevant Search, Shopping, and PMax search term insights if available.
- Keyword report for Search campaigns.
- Campaign and ad group mapping.
- Conversion action settings.

Required columns where available:

- campaign
- ad group
- keyword
- keyword match type
- search term
- cost
- impressions
- clicks
- conversions
- conversion value
- date
- conversion action
- network
- final URL or landing page

Optional but useful:

- assisted conversions,
- CRM lead quality,
- new vs returning customer,
- product category,
- profit margin,
- brand terms list,
- competitor terms policy.

## Before analysis

1. Confirm the campaign goal:
   - lead generation,
   - ecommerce revenue,
   - qualified pipeline,
   - new customer acquisition,
   - brand protection.
2. Confirm whether competitor terms should be excluded, reviewed, or intentionally kept.
3. Confirm whether informational queries can have value or should be blocked.
4. Exclude data inside the conversion lag window unless confirmed mature.
5. Identify brand terms, product names, competitor names, and high-value categories.
6. Set the review rhythm. A review every 3 days [heuristic] looks only at terms that are new since the previous review and sorts them into two piles: relevance-only risks (the term is unambiguously not the business, so no performance floor applies) and performance candidates (these wait for mature data and the evidence floors below). The 60–90 day window stays the evidence base for performance verdicts; the 3-day rhythm decides how soon a new irrelevant pattern is seen, not how much data a verdict needs. Neither rhythm applies a negative without approval.

## Analysis workflow

1. Normalize search terms:
   - lowercase,
   - trim whitespace,
   - remove punctuation where useful,
   - preserve original query for final output.
2. Group terms by:
   - intent,
   - campaign,
   - ad group,
   - keyword,
   - match type,
   - landing page,
   - product category.
3. Identify non-converting spend:
   - high-spend zero-conversion terms,
   - repeated low-spend terms sharing the same bad intent,
   - queries with poor CPA or ROAS,
   - queries misaligned with landing page intent.
4. Identify broad match drift:
   - search terms far from keyword intent,
   - irrelevant verticals,
   - informational queries in commercial campaigns,
   - B2B queries in B2C campaigns or the reverse,
   - job, free, support, PDF, template, definition, DIY, or research intent when not valuable.
5. Identify false positives:
   - assisted conversions,
   - low-volume but high-value terms,
   - brand protection terms,
   - competitor strategy terms,
   - long sales cycle queries.
6. Recommend negative keyword placement:
   - account-level shared list,
   - campaign-level,
   - ad-group-level.
7. Recommend negative match type:
   - exact,
   - phrase,
   - broad, only when safe.
8. Flag keywords that require match type tightening or structural changes rather than only negatives.

## Decision rules: negative keywords

Evidence floors before negating [heuristic]: a single term needs 10+ clicks or spend of 1x target CPA with zero conversions to be negated on performance (deliberately lower than wasted-spend-finder's 1.5-2.0x segment-cut floor: negating one term is cheap to reverse, cutting a segment is not); relevance-only negations (the term is unambiguously not the business) have no floor. A pattern group (terms sharing a token) can be negated together at 20+ combined clicks or 2x target CPA with zero conversions - group by 1-3 word n-grams before judging term by term. Long sales cycles extend judgment to the cycle window. These floors fit a mid-volume account; on a small account or a long cycle say which one you moved and why. Terms younger than the account's conversion lag stay in "watch" no matter how many clicks they have.

Vertical adjustments: lead gen treats zero-conversion terms with CRM-qualified history as converters; ecommerce weighs revenue and assisted value, not conversion count alone.

Use negative exact when:

- the exact query is irrelevant,
- close variants may still be valuable,
- the pattern is not broad enough to block safely.

Use negative phrase when:

- a repeated phrase signals bad intent,
- the phrase appears across many irrelevant queries,
- blocking variants is unlikely to remove valuable traffic.

Use negative broad cautiously when:

- the concept is universally irrelevant,
- the term has no likely valuable variants,
- the user's business context confirms exclusion is safe.

Use account-level negatives when:

- the concept is irrelevant across the entire account,
- no campaign should ever target that intent.

Use campaign-level negatives when:

- the intent is bad for one campaign but may be valuable elsewhere.

Use ad-group-level negatives when:

- the goal is query routing between ad groups,
- the term is relevant to the account but mismatched to that ad group.

## Practical example

Illustrative made-up account, not a real advertiser. E-commerce account with 6 Search campaigns and 1 Shopping campaign, about $14K/month spend, target CPA $45. Claude analyzes 4,200 unique search terms over 60 days (the last 7 days of data are held out as immature for this account's 7-day conversion lag). It surfaces 187 candidate queries with $2,100 of spend and zero conversions, in four patterns: 64 informational ("how to clean", "what is"), 48 competitor brand queries, 41 wrong-vertical matches (B2B queries hitting B2C campaigns), 34 queries for discontinued SKUs. Every candidate is sorted, none is applied: 41 wrong-vertical + 25 discontinued-SKU terms are relevance-only, proposed as exact or phrase negatives (66); 52 informational terms pass the 20+ combined clicks floor as grouped patterns, proposed as campaign-level negatives (52); 9 discontinued-SKU terms have an in-stock replacement, so they are routed to the replacement ad group, not negated (9); 12 informational terms show assisted conversions and stay under review (12); all 48 competitor terms are held until the owner states a competitor policy (48). Count check: 66 + 52 + 9 + 12 + 48 = 187. Output: 118 proposed negatives (66 + 52; account-level shared list for the wrong-vertical terms, campaign-level for the rest), 9 routing changes, 60 terms held back from the paste-ready list (12 under review + 48 competitor; the 9 routed terms are counted separately), and 12 broad match keywords flagged for tightening. The counterfactual false positive named for the approver: the phrase negative "how to clean" would also block the 12 assisted-conversion terms, so the 52 informational terms are proposed as exact negatives, not as that phrase, until the 12 are reviewed. Between runs, the 3-day review would catch a new wrong-vertical term the day after it appears, and leave a new zero-conversion informational term in watch until its lag window closes.

## Output format

### Executive summary

- Total search term spend analyzed.
- Estimated reducible or reallocatable spend.
- Number of negative keyword candidates.
- Main query drift patterns.
- Key caveats.

### Negative keyword plan

Provide a paste-ready table with:

- negative keyword
- match type
- placement level
- campaign / ad group / shared list
- source queries
- spend
- clicks
- conversions
- reason
- confidence
- risk note

### Pattern groups

Group by intent type, for example:

- informational intent
- competitor terms
- wrong vertical
- employment / jobs
- free / template / DIY
- support / login / troubleshooting
- irrelevant product category
- outdated product or SKU

### Broad match drift report

For each problematic keyword include:

- keyword
- match type
- campaign / ad group
- example bad queries
- spend
- conversions
- recommended fix

### Route to next

Wasted spend beyond search terms -> wasted-spend-finder-google-ads. Broad match drift tied to bidding -> bidding-strategy-sanity-check-google-ads. Lead quality doubts on converting terms -> offline-conversion-import-audit-google-ads.

### Data gaps

Name the exports or fields that were missing and which verdict each one would firm up.

## Guardrails

- Do not recommend negatives that may block profitable variants.
- Do not auto-negate competitor queries without business confirmation.
- Do not assume all zero-conversion queries are waste.
- Do not ignore assisted conversions or offline quality.
- Do not present search terms report as complete visibility into all queries.
- When a threshold in this skill does not fit the account's volume or vertical, say which one you adjusted and why.
