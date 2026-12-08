# Costco: active base value

Written 2026-12-08. `project1/records/COST_FY2026_FCFF_DCF_run_2026-10-19.md` is left unchanged as a historical record.

- **Active base: $365.52 per share.** This is the base terminal-RONIC case (25%) in `project1/data/COST_FY2026_forecast_assumptions.json`, at 8.5101% base WACC and 2.5% terminal growth. Low (8.5%) and high (28%) RONIC give $302.78 and $368.98.
- **Superseded: $303.55 per share.** This is the earlier terminal method (FY2031 FCFF × (1 + g), no RONIC). It was the active value until 2026-10-19, when the RONIC terminal replaced it. The prediction for that change (+$60–$65 from $303.55) was committed first as `5a97aa2`; see `project1/records/COST_FCFF_challenge_log.md`.
- `COST_FY2026_FCFF_DCF_run_2026-10-19.md` line 19 still calls $303.55 the "current" value. That record predates the RONIC change. `fcff_dcf.py` still prints $303.55 as its "Old FCFF × (1+g)" comparison row.
