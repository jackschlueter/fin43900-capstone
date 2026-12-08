# System baseline — decision date 2026-10-16

Run 2026-12-08 with `python system.py`. This is the system baseline, not a changed-input experiment. Education, not investment advice.

**Shared rate:** DGS10 10-year Treasury yield **5.09%**, observed 2026-10-16, read once from `data/dgs10_2026-11-03.csv` through `config.json`. Both components read it from there.

| Component | Where the rate enters | Baseline result |
|---|---|---|
| Costco (project1) | Cost of equity (rate + beta × 4.20% ERP) and pretax cost of debt (rate + 0.61% AA spread) → WACC low 8.1602% / base 8.5101% / high 8.7028% | **$302.78 / $365.52 / $368.98** per share (low / base / high terminal RONIC). Statement and DCF checks PASS. |
| Meridian (project2) | 10-year sleeve return in the Signal stress only. The base case keeps the 4.30% course training return. | Base case **0 / 20 / 25 / 55** (unchanged from Project 2). Signal stress **0 / 50 / 0 / 50**: return 6.55%, volatility 8.41%, 95% loss 7.28%, reserve 50%. Weights are bills / 10-year / IG / equity. |

## Files

- `system_output.json` — config and both components' date, vintage, rate and results.
- `costco_wacc_inputs.json` — Project 1's `wacc_inputs.json` with WACCs rebuilt from the shared rate. Only the `risk_free_rate_source` text differs from Project 1's file.
- `costco_fcff_dcf_output.txt` — Project 1's DCF output at the shared rate. **Byte-identical** to `project1/outputs/fcff_dcf_output.txt`. The rebuilt WACCs are rounded to 9 decimals, the precision Project 1 saved; at full precision one line (PV terminal value) differed by $0.01 and value per share did not.

## Vintage limitation

- The rate comes from the **2026-11-03 ALFRED vintage**, which is later than the 2026-10-16 decision date. No vintage dated on or before 2026-10-16 is saved, so the file is not point-in-time for the decision date.
- The 2026-10-16 value is **5.09% in both saved vintages** (2026-10-31 and 2026-11-03).
- Per the data card, **zero values differ** across the two vintages' common dates (21 dates, rechecked 2026-12-08). That is a two-vintage observation, not proof that ALFRED never revised the value.
- Project 1 took the same 5.09% from Treasury's par yield curve, published on 2026-10-16, so the value was knowable on the decision date even though this file was not.

## Why Meridian's signal differs from Project 2

Project 2's saved Signal row used **4.98%**, the latest observation (2026-10-29) in the 2026-10-31 vintage, and gave **5 / 40 / 0 / 55**. The system's decision date is **2026-10-16**, so the Signal row now uses that day's **5.09%** and gives **0 / 50 / 0 / 50**. The difference comes from the decision date moving, not from a changed model or input. Project 2's base case and its PILOT evidence are unchanged.
