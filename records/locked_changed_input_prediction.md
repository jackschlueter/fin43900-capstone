# Cross-Component Sensitivity Test: Pre-Run Prediction

**Analyst:** Jack Schlueter
**Date:** December 8, 2026
**Timestamp:** see the GitHub commit time for this file
**Test:** Shared 10-year Treasury yield sensitivity

**AI use for this record:** I wrote the predictions and did the arithmetic myself, without AI. Claude (Anthropic) reviewed my arithmetic and internal consistency, and assembled my own text into this file's formatting. I revised my Costco value range before the run after checking it against the saved terminal-value share (see section 3). No experimental model run was performed before this record was committed.

## 1. Input change

The 10-year Treasury yield decreases from 5.09% on October 16 to 4.91% on November 2, an 18-basis-point decline. All other inputs remain frozen at their October 16 values.

## 2. Baseline inputs and outputs

### Project 1: Costco DCF

| Input | Baseline |
|---|---|
| Risk-free rate | 5.09% |
| Base beta | 0.82848 |
| Equity risk premium | 4.20% |
| AA credit spread | 0.61% |
| Tax rate | 25% |
| Equity weight | 98.6136% |
| Debt weight | 1.3864% |
| Terminal growth | 2.50% |
| Base RONIC | 25% |
| Low-beta WACC | 8.1602% |
| Base WACC | 8.5101% |
| High-beta WACC | 8.7028% |
| Active base intrinsic value | $365.52 |

Previously recorded valuation outputs are $302.78, $365.52 and $368.98, with $365.52 designated as the active base.

### Project 2: Meridian portfolio

Weights are in the order: Treasury bills / 10-year Treasuries / investment-grade bonds / global equity.

| Input or output | Baseline |
|---|---|
| Return hurdle | 6.50% |
| Fixed 10-year training return | 4.30% |
| Base-case allocation | 0/20/25/55 |
| Base-case expected return | 6.51% |
| October 16 signal yield | 5.09% |
| October 16 signal-row allocation | 0/50/0/50 |
| Previously observed signal yield | 4.98% |
| Previously observed signal-row allocation | 5/40/0/55 |
| Optimization grid | 5 percentage points |

## 3. Project 1 prediction: Costco valuation

### WACC calculation

- Revised cost of equity: 4.91% + 0.82848 x 4.20% = 8.389616%
- Revised pretax cost of debt: 4.91% + 0.61% = 5.52%
- Revised after-tax cost of debt: 5.52% x (1 - 0.25) = 4.14%
- Revised WACC: (0.986136 x 8.389616%) + (0.013864 x 4.14%) = 8.3307%

I predict WACC will decline from 8.5101% to approximately 8.3307%, a decrease of about 17.94 basis points.

### Intrinsic value prediction

Terminal value share, from the saved base-case output (fcff_dcf_output.txt):

- PV of terminal value: $129,033.82M
- Enterprise value: $158,101.63M
- Terminal value share: 129,033.82 / 158,101.63 = 81.61%
- PV of explicit-period cash flows: 158,101.63 - 129,033.82 = $29,067.82M

Two effects of the lower WACC on terminal value, holding terminal growth at 2.50%:

- Higher terminal multiplier: (8.5101% - 2.50%) / (8.3307% - 2.50%) - 1 = 3.08% (about 16.64x to 17.15x)
- Less discounting over five years: (1.085101 / 1.083307)^5 - 1 = 0.83%
- Combined increase in PV of terminal value: (1.0308)(1.0083) - 1 = about 3.93%

Estimated dollar change:

- Terminal value: 129,033.82 x 3.93% = $5,071.03M
- Explicit-period cash flows: I estimate a 0.50% increase (my judgment, based on cash flows weighted roughly three years out): 29,067.82 x 0.50% = $145.34M
- Per share: (5,071.03 + 145.34) / 443.603 = $11.76
- Predicted value: 365.52 + 11.76 = $377.28

Cross-check by linear interpolation between the saved base and low-beta cases (saved grid, 2.50% growth, low-beta WACC 8.1602% = $389.18):

365.52 + (8.5101 - 8.3307) / (8.5101 - 8.1602) x (389.18 - 365.52) = $377.65

**Final predicted range: $376 to $379, central estimate $377.50, an increase of about 3.28%.**

**Pre-run revision:** my first range was $375 to $385 with a central estimate of $380. Checking it against the saved terminal-value share showed the upper end was not reachable by my own reasoning, so I narrowed it before committing. No experimental model run was performed.

## 4. Project 2 prediction: Meridian portfolio

### Does the original mix still qualify?

Sleeve returns used by the model: bills 3.50%, 10-year (signal row uses the dated yield), IG bonds 5.00%, global equity 8.00%.

- Original mix 0/50/0/50 at 5.09%: 0.50(5.09%) + 0.50(8.00%) = 6.545%
- Original mix 0/50/0/50 at 4.91%: 0.50(4.91%) + 0.50(8.00%) = 6.455%

At 4.91% the original mix misses the 6.50% hurdle by 4.5 basis points. The optimizer must therefore select a different allocation or report that none qualifies.

### Signal-row allocation

| Sleeve | Baseline | Prediction | Change |
|---|---|---|---|
| Treasury bills | 0% | 5% | +5 pp |
| 10-year Treasuries | 50% | 40% | -10 pp |
| Investment-grade bonds | 0% | 0% | 0 pp |
| Global equity | 50% | 55% | +5 pp |

I predict the 10-year sleeve weight will fall from 50% to about 40%, with an acceptable range of 35% to 45%. The lower yield reduces the 10-year sleeve's return, so I expect the optimizer to add equity exposure to restore the 6.50% hurdle. Because 4.91% is only seven basis points below the previously observed 4.98% signal, which produced 5/40/0/55, I expect the same grid point, although the discrete 5% grid adds uncertainty.

Expected return of the predicted mix:

(0.05 x 3.50%) + (0.40 x 4.91%) + (0.00 x 5.00%) + (0.55 x 8.00%) = 6.539%

This exceeds the 6.50% hurdle by 3.9 basis points.

### Base-case allocation

I predict the Meridian base case stays at 0/20/25/55 with an expected return of 6.51%. It uses the fixed 4.30% training return, not the dated Treasury yield, so the rate change should affect only the signal scenario. Any change to the base case would indicate an input-isolation failure.

## 5. Prediction hit and miss criteria

| Test | Hit criterion | Miss criterion |
|---|---|---|
| Costco WACC | Within 1 bp of 8.3307% | More than 1 bp from prediction |
| Costco intrinsic value | $376 to $379, inclusive | Outside predicted range |
| Costco valuation direction | Increase above $365.52 | Unchanged or decreases |
| Meridian 10-year sleeve weight | 35% to 45%, inclusive | Outside predicted range |
| Meridian full signal-row mix | Exactly 5/40/0/55 | Any sleeve differs |
| Meridian base-case allocation | Exactly 0/20/25/55 | Any sleeve changes |
| Meridian base-case return | Remains 6.51% at reported precision | Changes |
| Mandate compliance | All modeled constraints satisfied | Any modeled constraint violated |

The 10-year sleeve weight and the full signal-row mix are evaluated independently. A result can satisfy the 10-year range while missing the exact full-mix prediction.

An unexpected but mathematically valid allocation is a prediction miss, not a system failure. An unintended change to the base case, or an allocation that violates modeled constraints, is a system failure.

## 6. Primary uncertainty

I am least confident in the exact Meridian signal-row allocation, because the optimizer works on a discrete 5% grid and small changes in expected returns can cause disproportionate changes in optimal weights when feasibility thresholds are crossed.

The size of Costco's valuation increase is also uncertain. Terminal value is highly sensitive to WACC, my 0.50% explicit-period estimate is a judgment, and the FCFF discontinuity remains unresolved. I am more confident in the direction of the valuation change and in the WACC calculation than in the exact intrinsic value or portfolio allocation.
