# WACC changed-input record — FY2025 DCF

**Status before run:** Recorded before changing or running `src/dcf.py` at 8.4%. This is a local Git audit record. The earlier `COST_WACC_precalculation_expectation.md` was saved before WACC was calculated but was not committed before that calculation; it is not evidence of an AI-off valuation prediction.

**One planned change:** `src/dcf.py` `WACC = 0.10` to `WACC = 0.084`. Keep the FY2025 starting FCFF, five growth rates, 3% terminal growth, cash, debt, diluted shares, reverse-DCF target, and sensitivity-grid inputs exactly as they are. This isolates the base DCF discount-rate effect. The FY2026 rebase is a separate future exercise.

**Baseline:** The saved 10% DCF output is $324.5358 per diluted share; its terminal value is 73.40% of enterprise value.

**User's pre-run prediction, as stated in the conversation:** “That’s going to raise your valuation a lot, since terminal value is about 73% of it.” This gives direction, a qualitative size (“a lot”), and the reason. The user has **not supplied a numeric AI-off dollar or percentage estimate** of the value change. None is invented here. This record is therefore incomplete under the requested numeric prediction standard, even if committed before the run. It does not supersede the earlier footprint record as a fully specified locked experiment.

**Actual result (added after the run):** Changing only `WACC` to 8.4% raised the FY2025 DCF from **$324.5358 to $416.7330 per diluted share**, an increase of **$92.1972, or 28.41%**. The present value of terminal value rose to **78.66% of enterprise value**. The 9%–11% sensitivity-grid rows did not change because their separate inputs were held fixed. The reverse DCF still has no solution inside its original growth-shift bracket. Output: `outputs/dcf_wacc_8_4_output.txt`. This is an isolated FY2025 discount-rate sensitivity, not a FY2026-rebased valuation.

**Prediction versus result:** The result agrees with the user's pre-run direction and qualitative magnitude: value rose substantially, by $92.20 per share (28.41%). There was no numeric pre-run value estimate, so a numeric prediction error cannot be calculated or honestly called a match. The reason given was also borne out: the terminal-value present value increased by $39,410.8 million, accounting for **96.1% of the $41,009.6 million enterprise-value gain**. The five explicit years contributed the remaining $1,598.8 million.

**Diagnosis:** There is no directional difference to explain. The large gain follows from a lower discount rate applied to every cash flow and, especially, from narrowing the perpetuity denominator `WACC − terminal growth` from 7.0 to 5.4 percentage points while keeping 3% terminal growth fixed. The terminal component started at 73.40% of enterprise value and ended at 78.66%. The size cannot be judged against a numeric AI-off prediction because none was supplied before the run.

The old source comment still calls WACC a placeholder; it was left untouched so the script diff contains exactly one changed line.
