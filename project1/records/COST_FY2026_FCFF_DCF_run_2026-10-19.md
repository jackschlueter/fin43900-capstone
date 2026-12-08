# FY2026-based FCFF DCF run — October 16, 2026 valuation

Run on October 19, 2026: `python3 src/COST_three_statement_2027_2031.py`, then `python3 src/fcff_dcf.py`. Saved output: `outputs/fcff_dcf_output.txt`. The active forecast uses Costco's [FY2026 Form 10-K](https://www.sec.gov/Archives/edgar/data/909832/000090983226000093/cost-20260830.htm) and the judgments in `records/COST_FY2026_forecast_assumption_review.md`.

## Base WACC choice

Select the **0.82848 adjusted weekly beta** as the point case, between the same-cutoff raw weekly 0.744 and monthly 0.875 estimates. The standard adjustment allows some drift toward market beta rather than selecting the lowest raw estimate. The independent 0.87 quote checked after October 16 supports the choice but is not a valuation-date input. The full current method is in [the WACC record](COST_WACC_current_method.md). With the saved 5.09% October 16 Treasury yield, 4.20% October 1 implied equity risk premium, 4.275% after-tax market-proxy debt cost, and 98.6136% equity / 1.3864% debt weights, the calculation is:

`cost of equity = 5.09% + 0.82848 × 4.20% = 8.569616%`

`WACC = 8.569616% × 98.613616% + 4.275% × 1.386384% = 8.5100761%`

The raw-weekly and monthly-beta WACC cases are 8.1601793% and 8.7027514%. WACC and bridge debt both exclude lease liabilities. The selected base is a judgment within the dated range, not a company-reported return requirement. The previous 8.4760% run used the historical 2.4268% debt-cost proxy; its output is preserved in `outputs/fcff_dcf_historical_debt_cost_run.txt`.

## Result and the market gap

| October 16, 2026 measure | Amount |
|---|---:|
| Current FY2026-based FCFF DCF value per diluted share | **$303.55** |
| COST October 16 close | **$989.11** |
| Price less model value | **$685.56** |
| Model value as a share of market price | **30.7%** |

The [October 16 close](https://stockanalysis.com/stocks/cost/history/) is the sole benchmark for the active valuation. The historical FY2025 model values of $324.54 at 10% WACC and $416.73 after changing only WACC to 8.4% remain useful model checkpoints, but their earlier price comparisons belong to historical work. The corrected model's $303.55 is **$113.18 below** the $416.73 checkpoint.

The isolated FY2025 WACC cut raised the old value by $92.20. **The $113.18 difference is not an isolated FY2026 rebase effect**: the active calculation also changes the FCFF forecast, terminal growth from 3% to 2.5%, excess-cash policy, debt, shares, and WACC from 8.4% to 8.5101%. The old DCF extrapolated $7,952.3 of FY2025 starting FCFF at 6.5583% each year. The [FY2026 actual FCFF check](COST_FY2026_actual_FCFF_check.md) shows that FY2026 cash-flow-derived FCFF rose to about $9,491, while the new linked model drops to $6,004.58 in FY2027. This abrupt drop must be reconciled before interpreting the valuation gap as an investment conclusion.

At the new base, enterprise value is **$130,610.91 million**; adding $10,207 million eligible cash and subtracting $6,162 million debt gives **$134,655.91 million** equity value, divided by an estimated 443.603349 million diluted shares. Present value of terminal value is **77.74% of enterprise value**. The saved grid ranges from **$276.74 to $416.28** per share over the saved WACC and terminal-growth cases. Holding the five forecast FCFF amounts fixed, the October 16 market close implies **6.94% perpetual terminal growth** at the base WACC. This is a reverse-DCF diagnostic, not a forecast.

The run passed the terminal-growth domain, value monotonicity, and enterprise-to-equity bridge checks. The forecast run passed the FY2026 filing reconciliation and every forecast-year articulation check. Those checks do **not** establish that the FY2027 FCFF forecast is economically continuous with FY2026 actuals. The model's flat non-operating balances and omitted dividends are documented separately in the assumption review.
