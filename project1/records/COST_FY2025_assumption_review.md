# Historical FY2025 assumption inventory before the FY2026 review

This record captures the assumptions present immediately after the FY2026 opening-balance rebase. The FY2025-based drivers have since been reviewed and the current model reads `data/COST_FY2026_forecast_assumptions.json`; see `records/COST_FY2026_forecast_assumption_review.md` for each decision. At the time of this inventory, the forecast read every value in `base_assumptions` **unchanged** from `data/COST_proforma_sensitivity_base_inputs.json`. Its opening balance sheet, FY2026 base income statement, and FY2027–FY2031 contractual debt maturities came from `data/COST_FY2026_reported_inputs.json`.

| Saved assumption | Unchanged value | FY2025 reference still embedded |
|---|---:|---|
| `SALES_GROWTH` | 0.06 | Chosen near FY2025 comparable sales growth, below FY2025 reported net-sales growth. |
| `BASE_PAID_MEMBER_GROWTH` | 0.063 | Rounded growth in paid members from FY2024 to FY2025. |
| `PAID_MEMBER_GROWTH` | 0.063 | Base scenario copies that FY2025-era member-growth judgment. |
| `OPENING_WAREHOUSE_SQFT_PER_STORE` | 147000.0 | Approximate warehouse size taken from the FY2025 10-K; still used as the scenario denominator with a FY2026 opening year. |
| `WAREHOUSE_SQFT_PER_STORE` | 147000.0 | Forecast fleet-average footprint judgment anchored to the FY2025 figure. |
| `MERCHANDISE_GROSS_MARGIN` | 0.111 | Chosen near FY2025 merchandise gross margin. |
| `SGA_TO_GROSS_PROFIT` | 0.71 | Chosen near FY2025 SG&A as a share of calculated gross profit. |
| `INVENTORY_DAYS` | 28.0 | Chosen near FY2025 average inventory days. |
| `DEPRECIATION_TO_PPE` | 0.076 | Chosen near FY2025 D&A divided by ending net PP&E. |
| `CAPEX_TO_SALES` | 0.02 | Chosen near FY2025 additions to PP&E divided by net sales. |
| `TAX_RATE` | 0.25 | Chosen near FY2023–FY2025 effective tax rates; includes FY2025 in its basis. |
| `RECEIVABLES_TO_SALES` | 0.011866830670737129 | FY2025 receivables / FY2025 net sales. |
| `OTHER_CURRENT_ASSETS_TO_SALES` | 0.006583627256290939 | FY2025 other current assets / FY2025 net sales. |
| `ACCOUNTS_PAYABLE_TO_MERCH_COST` | 0.08246833912775235 | FY2025 accounts payable / FY2025 merchandise costs. |
| `ACCRUED_PAYROLL_TO_SALES` | 0.019284062953851627 | FY2025 accrued salaries and benefits / FY2025 net sales. |
| `MEMBER_REWARDS_TO_SALES` | 0.009918047363585168 | FY2025 accrued member rewards / FY2025 net sales. |
| `DEFERRED_FEES_TO_FEES` | 0.5361638173962051 | FY2025 deferred membership fees / FY2025 membership fees. |
| `OTHER_CURRENT_LIABS_TO_SALES` | 0.024133791754349567 | FY2025 other current liabilities, after the older model's current-debt reclassification, / FY2025 net sales. |
| `SBC_TO_SALES` | 0.0031862236580811523 | FY2025 cash-flow stock compensation of $860 million / FY2025 net sales. |
| `INTEREST_TO_DEBT` | 0.026606772633033862 | FY2025 interest expense of $154 million / FY2025 net carrying debt of $5,788 million. This remains the three-statement **forecast interest assumption**, despite the separate 2.43% FY2026 historical WACC debt-cost estimate. |

`FEE_GROWTH` (0.07) is an unchanged judgment about member growth and upgrades, not a direct FY2025 financial-statement ratio. `MINIMUM_CASH` (10000.0) was a judgment near FY2024 ending cash. `COST_OF_EQUITY` (0.10) and `TERMINAL_GROWTH` (0.025) are older judgments; `COST_OF_EQUITY` is not used by the new FCFF DCF, while `TERMINAL_GROWTH` is read unchanged. `SHARES_MILLIONS` (443.514) came from the May 2026 10-Q and is not used in the new enterprise-to-equity bridge, which awaits valuation-date diluted shares. These are included here so the complete saved assumption set is visible, although they are not directly sourced to FY2025.

The input file also retains a **FY2025-sourced** `opening` block and FY2026–FY2030 `debt_repayments` schedule for reproducing old sensitivity runs. The active model does **not** use those fields: it reads FY2026 opening figures and FY2027–FY2031 contractual maturities from the FY2026 10-K data file. No saved assumption value was revised as part of the rebase.

The bridge was subsequently filled and documented in `records/COST_bridge_inputs_decision.md`. The active FCFF DCF remains blocked only on `data/wacc_inputs.json` `wacc_base`.
