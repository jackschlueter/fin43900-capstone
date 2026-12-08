# Current COST WACC — October 16, 2026

The active FY2026-based FCFF DCF uses a **8.5101% base WACC**. All market observations are dated on or before the October 16 valuation date; the calculation was run on October 19. Inputs and full precision are in `data/wacc_inputs.json`.

| Input | Base | Basis |
|---|---:|---|
| 10-year Treasury yield | 5.09% | [U.S. Treasury](https://home.treasury.gov/resource-center/data-chart-center/interest-rates/TextView?field_tdr_date_value=202610&type=daily_treasury_yield_curve), October 16, 2026 |
| U.S. implied equity risk premium | 4.20% | [Damodaran](https://pages.stern.nyu.edu/~adamodar/New_Home_Page/home.htm), October 1 monthly observation available by valuation date |
| **Selected beta** | **0.82848, adjusted weekly** | `0.67 × 0.744 raw weekly + 0.33 × 1.0`; between the 0.744 raw-weekly low and 0.875 raw-monthly high |
| Cost of equity | 8.569616% | `5.09% + 0.82848 × 4.20%` |
| AA corporate option-adjusted spread | 0.61% | [FRED BAMLC0A2CAA](https://fred.stlouisfed.org/data/BAMLC0A2CAA), October 16, 2026 |
| Pretax market cost of debt | 5.70% | 5.09% Treasury + 0.61% AA index spread |
| After-tax cost of debt | 4.275% | 5.70% × (1 − 25% forecast tax rate) |
| Capital weights | 98.613616% equity, 1.386384% debt | October 16 market capitalization and FY2026 reported debt, including current portion and excluding leases |

**Why adjusted beta:** Costco's measured 0.744 weekly beta is the lowest estimate. A standard adjustment allows some drift toward a market beta of 1.0, while the result stays between the dated weekly and monthly estimates. The independent 0.87 provider figure checked October 19 supports the direction but is not an October 16 input. The low and high WACC cases continue to use the raw 0.744 and 0.875 betas.

`WACC = 8.569616% × 98.613616% + 4.275% × 1.386384% = 8.5100761%`. With the same debt cost and weights, the raw-weekly low is 8.1601793% and raw-monthly high is 8.7027514%.

The AA index spread is a high-grade market borrowing-cost **proxy**, not a quoted Costco bond spread. [S&P Global Ratings reported upgrading Costco to AA/Stable in January 2025](https://www.spglobal.com/_assets/documents/ratings/research/101612430.pdf), which supports the rating-bucket choice; that source is not a fresh October 2026 bond quote. FRED's option-adjusted spread is measured against a spot Treasury curve; adding it to a 10-year par yield is an approximation. The earlier 2.4268% pretax result from FY2026 interest expense divided by average carrying debt is retained in the JSON as a **historical coupon-cost reference only**. It includes some finance-lease interest and is below the valuation-date risk-free rate, so it is not the active market cost of new debt. The change from that old input raises base WACC by 0.0340 percentage points and lowers the DCF from $305.28 to $303.55 per share; see `records/COST_FY2026_FCFF_DCF_run_2026-10-19.md`.
