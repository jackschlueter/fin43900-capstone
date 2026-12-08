# Project 1 — Edition B

## Decision and its user

Decision: whether to initiate a long position in Costco Wholesale Corporation (NASDAQ: COST) for the fund portfolio.

User: the fund's investment committee. This is a research recommendation, not a trade instruction.

## Company and valuation date

Company: Costco Wholesale Corporation (COST; CIK 0000909832), as identified in [Edition A](Costco_2026-09-03_project-1-edition-a.md).

Valuation date: **October 16, 2026 market close**. The closing price was **$989.11 per share**. Costco's FY2026 Form 10-K had been filed before that date. [Valuation-date memo](COST_valuation_date_memo.md).

The DCF enterprise-to-equity bridge uses **443.603349 million diluted shares** as a valuation-date *estimate*, derived from **443.129349 million** shares outstanding reported for September 29 plus a **0.474 million** fiscal-year average incremental diluted RSU effect. It is not a reported October 16 diluted count. The displayed DCF output rounds the denominator to **443.603 million**. [Bridge-input decision](COST_bridge_inputs_decision.md); [DCF output](../outputs/fcff_dcf_output.txt).

## Current thesis

**Watch / defer.** The current DCF and BJ peer cross-checks are below the October 16 closing price, while the forecast cash-flow discontinuity still needs review. The recommendation is conditional on the operating evidence, not a trade instruction. [Valuation-date memo](COST_valuation_date_memo.md).

- **Initiate:** Consider below about **$300 per share**, near the low-RONIC DCF case, after reconciling the FY2027 cash-flow drop and confirming membership strength; alternatively, require sourced evidence for a much longer growth runway that raises defensible value above the market price with a margin of safety. [Recommendation lines](COST_valuation_date_memo.md).
- **Watch/defer:** At the October 16 **$989.11** close, Costco's strong operating record warrants monitoring, while the current DCF and BJ cross-checks do not support entry and the forecast cash-flow discontinuity remains unresolved. [Recommendation lines](COST_valuation_date_memo.md).
- **Do not initiate:** If paid-member growth stays near **3%** and merchandise gross margin near **10.8%** for several years, treat the durable-membership thesis as impaired even if the share price falls. A concurrent decline in renewal would strengthen that conclusion; renewal is not separately shocked in the model. [Recommendation lines](COST_valuation_date_memo.md).

## Known evidence with sources

- **Filed FY2026 performance:** Net sales were **$297,247 million**, membership fees **$5,907 million**, and operating income **$11,685 million**. The FY2026 review records **84.1 million paid members**, **25 net new warehouses**, and an **11.09%** reported merchandise gross margin. [FY2026 assumption review](COST_FY2026_forecast_assumption_review.md); [FCFF challenge log](COST_FCFF_challenge_log.md).
- **Filed cash flow and financing:** Operating cash flow was **$15,817 million**, capital additions **$6,435 million**, and interest expense **$145 million**. The cash-flow-derived FY2026 FCFF is **$9,491.20 million**, which includes noncash addbacks that the forecast FCFF definition does not treat identically. [Actual FCFF check](COST_FY2026_actual_FCFF_check.md); [FCFF challenge log](COST_FCFF_challenge_log.md).
- **Capital and share bridge:** Reported FY2026 cash was **$20,207 million** and current plus long-term debt **$6,162 million**. The DCF adds **$10,207 million** of cash above the existing **$10,000 million** operating-cash floor, excludes lease liabilities from debt, and uses the estimated diluted share basis described above. The cash floor is a model judgment, not a Costco-reported minimum. [Bridge-input decision](COST_bridge_inputs_decision.md); [DCF output](../outputs/fcff_dcf_output.txt).
- **Discount rate:** Base WACC is **8.5101%**, using the October 16 **5.09%** Treasury yield, **0.82848** adjusted beta, an October 1 **4.20%** implied ERP, **5.70%** pretax market debt-cost proxy, and **25%** forecast tax rate. The saved WACC range is **8.1602%–8.7028%**. The debt spread is an AA index proxy, not a Costco bond quote. [Current WACC method](COST_WACC_current_method.md); [DCF output](../outputs/fcff_dcf_output.txt).
- **FCFF DCF:** With the unchanged FY2027–FY2031 explicit forecast, base WACC, and **2.5%** terminal growth, the low/base/high terminal-RONIC cases of **8.5% / 25% / 28%** produce **$302.78 / $365.52 / $368.98 per share**. The base case has **$158,101.63 million** enterprise value and an **81.61%** present-value terminal share of EV. The saved terminal-growth and WACC checks pass. [DCF output](../outputs/fcff_dcf_output.txt); [terminal-return decision](COST_FCFF_challenge_log.md).
- **BJ comparison:** On October 16 prices, COST traded at **29.55× EV/EBITDA** and **47.64× P/E**, versus BJ at **11.74×** and **22.53×**. BJ's multiples imply **$412.01** and **$467.67** per COST share, respectively. These are separate market cross-checks, not an average with the DCF; BJ's earnings period differs from Costco's. [EV-multiples output and definitions](../outputs/ev_multiples_output.txt); [valuation-date memo](COST_valuation_date_memo.md).
- **Named downside:** The membership-erosion case uses **3%** paid-member growth and **10.8%** merchandise margin against **4%** and **11.1%** base inputs. With base WACC and RONIC, FY2031 revenue moves from **$445,432.68 million to $424,425.54 million**, EBIT from **$16,861.89 million to $15,698.36 million**, FCFF from **$8,956.88 million to $8,207.55 million**, and value from **$365.52 to $340.64 per share**. Scenario articulation and DCF checks pass. [Scenario output](../outputs/scenario_output.txt); [scenario rationale](COST_valuation_date_memo.md).

## Consequential assumptions

- **Market discounting:** Adjusted beta **0.82848** sits between raw weekly **0.744** and monthly **0.875**; the **5.09%** Treasury yield, **4.20%** implied ERP, and **5.70%** pretax debt-cost proxy determine the active WACC. A different dated beta or Costco-specific borrowing yield would change it. [Assumption challenge log](assumption_challenge_log.md).
- **Operating path:** The forecast assumes **8%** annual net-sales growth, **4%** reference paid-member growth, and **11.1%** merchandise margin. Member growth, openings, comparable sales, renewal, and mix must support those paths without double-counting growth. [Assumption challenge log](assumption_challenge_log.md).
- **Reinvestment and terminal value:** Forecast capex is **2.3% of sales**, about **$7.4 billion** in FY2027; terminal growth is **2.5%** and base return on new invested capital **25%**. Long-run returns and the abrupt move from explicit growth to perpetuity are major valuation judgments. [Assumption challenge log](assumption_challenge_log.md); [DCF output](../outputs/fcff_dcf_output.txt).
- **Accounting and bridge policy:** Stock-based compensation is treated as a shareholder cost and is not added back to forecast FCFF. Lease liabilities are excluded from WACC debt, the DCF bridge, and the EV multiples; finance-lease cash-flow treatment remains incomplete. [Assumption challenge log](assumption_challenge_log.md); [lease audit](COST_FCFF_challenge_log.md).

## Unknowns

- The FY2026 cash-flow-derived **$9,491.20 million** FCFF and FY2027 forecast **$6,004.58 million** FCFF are not definitionally identical. The saved reconciliation explains some of the gap, but detailed cash-flow movements are not separately reported for every forecast working-capital line. The economic continuity of forecast FCFF remains uncertain. [Actual FCFF check](COST_FY2026_actual_FCFF_check.md); [FCFF challenge log](COST_FCFF_challenge_log.md); [reconciliation output](../outputs/fcff_reconciliation.txt).
- New-warehouse cohort returns and the duration of excess returns on invested capital have not established that the **25%** terminal RONIC can persist. A longer explicit growth fade has not been modeled. [Assumption challenge log](assumption_challenge_log.md); [terminal-return decision](COST_FCFF_challenge_log.md).
- The bridge's operating-cash floor and valuation-date diluted share count are estimates; actual required operating cash and an October 16 diluted share count are not reported. [Bridge-input decision](COST_bridge_inputs_decision.md).
- Finance-lease principal and interest are not fully reconciled to the lease-excluding FCFF and debt convention. [Lease audit](COST_FCFF_challenge_log.md).
- The member-growth and margin downside is a modeled stress, not observed sustained deterioration; renewal is not separately shocked. The combined membership-erosion/low-RONIC value discussed in the memo is an estimate, not a run. [Valuation-date memo](COST_valuation_date_memo.md); [scenario output](../outputs/scenario_output.txt).
- The Week 2 synthetic-case known-answer test remains pending because the case inputs are unavailable; the cold run also records one reconciliation-script stop for missing filing detail. These limits reduce validation confidence. [Validation record](validation_record.md); [cold-run log](../outputs/coldrun_log.txt).

## Falsification question

Edition A asked: “What evidence over the next two quarters would show that Costco's membership model is no longer converting warehouse expansion and higher member fees into sustainable per-share free-cash-flow growth?” [Edition A](Costco_2026-09-03_project-1-edition-a.md).

**Not answered yet.** FY2026 member, sales, fee, and warehouse results show operating strength, and the saved membership-erosion stress tests weaker growth and margin. Neither supplies the later two-quarter evidence or resolves the FY2026-to-FY2027 FCFF continuity question. [FY2026 assumption review](COST_FY2026_forecast_assumption_review.md); [scenario output](../outputs/scenario_output.txt); [actual FCFF check](COST_FY2026_actual_FCFF_check.md).

## Changes since Edition A

| Item | Edition A | Edition B | What changed it |
|---|---|---|---|
| Thesis | Watch/defer pending a defensible value and margin of safety. | Watch/defer with documented initiate and do-not-initiate conditions. | The [valuation-date memo](COST_valuation_date_memo.md) sets the current decision lines; [Edition A](Costco_2026-09-03_project-1-edition-a.md) remains the frozen baseline. |
| Valuation basis | August 31, 2026 market snapshot at **$943.89/share**; FY2025 financial evidence and no linked current DCF in the edition. | October 16, 2026 close at **$989.11/share**; filed FY2026 base, FY2027–FY2031 forecast, DCF bridge, and BJ comparison. | [Edition A](Costco_2026-09-03_project-1-edition-a.md); [valuation-date memo](COST_valuation_date_memo.md); [forecast output](../outputs/COST_three_statement_2027_2031.txt). |
| Key assumptions | Renewal, new-store returns, competition, and a premium multiple were qualitative risks. | Explicit **8.5101%** base WACC, **2.5%** terminal growth, **25%** base terminal RONIC, **8%** net-sales growth, and **2.3%** capex-to-sales are challenged and sourced. | [Edition A](Costco_2026-09-03_project-1-edition-a.md); [assumption challenge log](assumption_challenge_log.md); [current WACC method](COST_WACC_current_method.md). |
| Confidence | An initial thesis with no supported intrinsic-value range in the edition. | More testable because the filed-base pro-forma, DCF, BJ comparison, downside, and saved checks exist; confidence remains limited by FCFF continuity, terminal-return judgment, and the documented validation gaps. | [Edition A](Costco_2026-09-03_project-1-edition-a.md); [DCF output](../outputs/fcff_dcf_output.txt); [scenario output](../outputs/scenario_output.txt); [validation record](validation_record.md). |
