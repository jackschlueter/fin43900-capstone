# Enterprise-to-equity bridge inputs — October 16, 2026 valuation

Dollar amounts are USD millions; the share count is millions of shares. Reported amounts come from Costco's FY2026 [Form 10-K](https://www.sec.gov/Archives/edgar/data/909832/000090983226000093/cost-20260830.htm), filed before the valuation date.

- **Cash:** $20,207, reported cash and cash equivalents at August 30, 2026.
- **Excess cash:** $10,207 = $20,207 cash less the existing $10,000 minimum-cash assumption in `data/COST_proforma_sensitivity_base_inputs.json`. This treats the $10,000 as operating cash. It is an existing model judgment, not an amount identified by Costco as required operating cash. The bridge does not include the separately reported short-term investments.
- **Debt:** $6,162 = $2,248 current portion of long-term debt + $3,914 long-term debt, excluding the current portion. This matches `data/wacc_inputs.json`.
- **Leases:** $4,019 in total lease liabilities is recorded for transparency, but `leases_as_debt` is false. The existing WACC debt weights exclude leases, so the EV-to-equity bridge does not subtract them. The single debt convention is documented in `records/COST_debt_policy.md`.
- **Diluted shares:** 443.603349 million is an estimate for October 16, not a reported count on that date. It equals the latest reported 443.129349 million shares outstanding on September 29, 2026 plus the FY2026 weighted-average incremental diluted RSU effect of 0.474 million. The RSU adjustment is a fiscal-year average proxy; actual diluted shares on October 16 were not disclosed in the 10-K. The FY2026 weighted-average diluted count itself is 444.427 million, which is less suitable as a point-in-time denominator.

The bridge still needs a base WACC in `data/wacc_inputs.json` before `src/fcff_dcf.py` can calculate value per share. No WACC value was selected while filling this bridge.
