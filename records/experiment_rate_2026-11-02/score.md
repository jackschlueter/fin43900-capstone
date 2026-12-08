# Experiment score: rate_2026-11-02

Mechanical scoring of `system_output.json` in this folder against the hit/miss table in `records/locked_changed_input_prediction.md` (section 5). Run once, 2026-12-08, after prediction commit 2f8c8d1.

| Test | Hit criterion | Actual | Result |
|---|---|---|---|
| Costco WACC | Within 1 bp of 8.3307% | 8.3307% (0.00 bp from prediction) | HIT |
| Costco intrinsic value | $376 to $379, inclusive | $377.29 | HIT |
| Costco valuation direction | Increase above $365.52 | $377.29 vs $365.52 | HIT |
| Meridian 10-year sleeve weight | 35% to 45%, inclusive | 40% | HIT |
| Meridian full signal-row mix | Exactly 5/40/0/55 | 5/40/0/55 | HIT |
| Meridian base-case allocation | Exactly 0/20/25/55 | 0/20/25/55 | HIT |
| Meridian base-case return | Remains 6.51% at reported precision | 6.51% | HIT |
| Mandate compliance | All modeled constraints satisfied | return >= 6.50% hurdle: yes; reserve >= 3%: yes; 95% loss <= 10%: yes; long-only: yes; weights sum to 100%: yes | HIT |

**8 of 8 hit.**
