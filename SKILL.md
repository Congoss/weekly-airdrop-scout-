---
name: weekly-airdrop-scout
description: Discover, filter, and rank cryptocurrency airdrops and reward campaigns, with emphasis on the NEAR ecosystem. Use when asked to find active or new crypto airdrops, detect fresh campaigns, filter scams, compare opportunities, or return a structured top-opportunities report.
---

# Weekly Airdrop Scout

## Use

Use this skill to automate discovery of new and active crypto reward opportunities, then rank them by legitimacy, accessibility, and expected value.

## Discovery Flow

1. Scan public sources in order: DefiLlama, Airdrops.io, official project pages, GitHub repos, and official social channels.
2. Treat a campaign as new when the announcement is recent, the social mentions are recent, or the project repo has been updated recently.
3. Treat a campaign as active only when the listing is still live, the deadline has not passed, and the campaign page is reachable.
4. Remove duplicates by normalizing project name, category, and official URL.
5. Reject obvious scams and low-quality campaigns.
6. Rank the remaining results and return the top opportunities.

## Validation Rules

- Reject anonymous teams for high-value campaigns.
- Reject upfront payment, private-key requests, or "click to claim" style traps.
- Prefer projects with public docs, verified contracts, and active GitHub/social signals.
- Filter expired campaigns and weak false positives.
- Prefer live public data first; use a curated fallback list only when sources fail.

## NEAR Prioritization

Prioritize NEAR ecosystem campaigns when they are competitive.

Use bonus scoring for:

- HOT Protocol
- Rhea Finance
- Near AI
- Sender Wallet
- Ref Finance
- Burrow
- Meta Pool
- Veax
- Bitte Protocol
- Near Intents

## Output

Return a markdown report with:

- project name
- category
- description
- required tasks
- difficulty
- reward potential
- legitimacy score
- final score
- source URL
- deadline
- reason for ranking

If live data is unavailable, say that the result is based on the curated fallback list.
