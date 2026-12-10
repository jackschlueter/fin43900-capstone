# Visible output: inputs, dates, results and decision

A readable summary that needs no code to view. Every number below is copied from the saved records named in each section, and the decision is copied from `docs/decision-memo.md`. No value here was computed for this page.

## As-of dates and data vintage

| Item | Value | Source |
|---|---|---|
| Decision date | 2026-10-16 | `records/baseline_2026-10-16/system_output.json` (`config.decision_date`) |
| Baseline rate observation date | 2026-10-16 | same file (`config.rate_observation_date`) |
| Experiment rate observation date | 2026-11-02 (experiment `rate_2026-11-02`) | `records/experiment_rate_2026-11-02/system_output.json` |
| DGS10 ALFRED vintage | 2026-11-03, which is after the decision date (`vintage_after_decision_date: true`) | both `system_output.json` files; limitation explained in `records/baseline_2026-10-16/README.md` |

## Material inputs

| Input | Value | Source |
|---|---|---|
| 10-year Treasury yield (DGS10), shared by both components | 5.09% (baseline); 4.91% (experiment) | both `system_output.json` files |
| Costco equity risk premium | 4.20% (Damodaran US implied ERP, dated 2026-10-01) | `records/baseline_2026-10-16/costco_wacc_inputs.json` |
| Costco beta: low / base / high | 0.744 / 0.82848 / 0.875 | same file (`beta`, `beta_adjusted_reference`, `beta_high`) |
| Costco AA credit spread | 0.61% (2026-10-16) | same file |
| Costco model tax rate | 25% | same file (`cost_of_debt_tax_rate`) |
| Costco capital weights: equity / debt | 98.6136% / 1.3864% | same file |
| Costco share price | $989.11 (close, 2026-10-16) | same file (`capital_weights_equity_price`) |
| Costco terminal growth | 2.50% | `records/baseline_2026-10-16/costco_fcff_dcf_output.txt` |
| Meridian 10-year training return (base case) | 4.30% | both `system_output.json` files (`training_ten_year_return`) |
| Meridian return hurdle / minimum reserve / proposed 95% loss limit | 6.50% / 3% / 10% | `docs/decision-memo.md`, Section 1 |

## Key results

### Costco value per share (base WACC; terminal RONIC cases low / base / high)

| Run | Base WACC | Low | Base | High |
|---|---|---|---|---|
| Baseline, 5.09% | 8.5101% | $302.78 | $365.52 | $368.98 |
| Experiment, 4.91% | 8.3307% | $312.09 | $377.29 | $380.89 |

Source: both `system_output.json` files; RONIC case labels from `records/baseline_2026-10-16/costco_fcff_dcf_output.txt`.

### Meridian allocations (bills / 10-year / IG / equity)

| Run | Mix | Expected return | Volatility | Modeled 95% loss | Reserve |
|---|---|---|---|---|---|
| Base case, baseline and experiment (4.30% training return) | 0/20/25/55 | 6.51% | 9.4417% | 9.0216% | 20% |
| Signal stress, baseline (5.09%) | 0/50/0/50 | 6.545% | 8.4054% | 7.2818% | 50% |
| Signal stress, experiment (4.91%) | 5/40/0/55 | 6.539% | 8.9647% | 8.208% | 45% |

Source: both `system_output.json` files.

### Locked experiment score

8 of 8 pre-registered criteria were scored HIT. Source: `records/experiment_rate_2026-11-02/score.md`. The prediction was committed before the run: `records/locked_changed_input_prediction.md`.

### FCFF reconciliation (USD millions)

| Item | Value |
|---|---|
| FY2026 actual FCFF | 9,491.20 |
| FY2027 forecast FCFF | 6,004.58 |
| Gap | 3,486.62 |
| Guard-verified items, net: before / after analyst adjustment | 1,869.00 / 1,823.75 |
| Not accounted for: before / after analyst adjustment | 1,617.62 / 1,662.87 |
| Analyst adjustment | tax item 83 → 37.75 |
| Status | Open; the gap is not resolved |

Source: `records/ai_runs/20261209T214254Z_reconciliation.json` and `records/analyst_adjustments.json`.

### Cross-component check

PASS on the system's inputs. FAIL, with five reasons, on the rates the two original projects actually used. Source: `records/cross_component_failure_demo.md`.

## Committee decision

These labels are copied verbatim from `docs/decision-memo.md`. They are my decision as the analyst, not computed by the system.

- Portfolio action: PILOT
- System verdict: REVISE

The conditions, reversal triggers and reasons are in `docs/decision-memo.md`.
