# COST beta validation — October 16, 2026 valuation date

## Choice: beta range

Use **0.744 to 0.875 as the beta sensitivity range**. The later FY2026 FCFF DCF run selected the adjusted-weekly 0.82848 as its base beta, documented in `records/COST_FY2026_FCFF_DCF_run_2026-10-19.md`. `src/costco_beta.py` calculates the 0.744 low case from five years of weekly adjusted closing prices for COST and the S&P 500 (`^GSPC`), with 260 matched returns through October 16, 2026. Running the same dated script at monthly frequency gives the 0.875 high case with 59 matched returns; its October 2026 bar is a partial month through October 16. The saved results are `outputs/beta_output.txt` and `outputs/beta_monthly_output.txt`. Reproducibility supports the measurements, but it does not justify using only the lowest beta.

The common adjusted-beta formula gives `0.67 × 0.744 + 0.33 × 1.0 = 0.82848`, or **0.828**, inside the range. [Babson College's Bloomberg beta guide](https://libguides.babson.edu/beta/Bloomberg) describes the formula.

## Independent source check

[Stock Analysis](https://stockanalysis.com/stocks/cost/statistics/) reported COST **five-year beta of 0.87** when checked October 19, 2026. [Yahoo Finance's COST quote](https://uk.finance.yahoo.com/quote/COST/) also displayed **0.87** as its “Beta (5Y monthly)” in its indexed quote page. The outside figure is close to the same-cutoff monthly estimate of 0.875 and closer to the adjusted weekly reference of 0.828 than to raw weekly 0.744. Because the outside quote was checked after the valuation date, it is a validation check, not an October 16 input. The exact provider method has not been independently reproduced.

## Effect on cost of equity

Using the October 16 nominal Treasury yield of **5.09%** and [Damodaran's October 1 implied U.S. equity risk premium of **4.20%**](https://pages.stern.nyu.edu/~adamodar/New_Home_Page/home.htm), CAPM cost of equity is **8.2148%** at beta 0.744 and **8.7650%** at beta 0.875, a **0.5502-percentage-point spread**. The adjusted-beta reference of 0.82848 gives **8.5696%**. The ERP is a market-wide monthly observation available before the October 16 valuation date.

The old DCF's **10% WACC was an unresolved placeholder** and uses FY2025 financials. Its saved per-share values are historical classroom results, not October 16 valuations. The FY2026-based FCFF DCF has since been run at the selected 8.5101% base WACC using a market debt-cost proxy; see `records/COST_WACC_current_method.md`. The archived DCF and its original output remain historical records.

## Five-year window

The dated window runs from October 16, 2021 through October 16, 2026. It includes both the unusual 2021–2022 market conditions and later years, rather than relying only on a calm recent period. Those earlier swings may not represent future conditions, and beta can change as the company and market change. A shorter recent window would be a useful additional check before locking a final cost of equity.
