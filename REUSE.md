# Reuse disclosure

What this capstone reused from earlier work and what was written new for it. Every statement below was checked against this repository, its git history, and the read-only source clones in `_source/` (git-ignored) on 2026-12-09. Anything that could not be checked is marked **unverified**.

## Reused from Project 1 (Costco FCFF DCF), in `project1/`

| What | Where | Origin and check |
|---|---|---|
| Model code: `fcff_dcf.py`, `COST_three_statement_2027_2031.py`, `fcff_reconciliation.py` and the other Project 1 scripts | `project1/src/` | Copied from the local Project 1 folder (`../Jack Schlueter/src/`) in commit `4c97da9`. The 11 scripts are byte-identical to the local folder and to the GitHub repo [Project-1-439](https://github.com/jackschlueter/Project-1-439) at commit `049218a`. `project1/src/archive/` is in the local folder but not in that GitHub repo. |
| Data: 10-K text files, WACC, market and forecast inputs, `sources.md` | `project1/data/` | Copied in commit `4c97da9`; identical to the local folder except for the Phase 4a additions listed below. |
| Saved outputs and records | `project1/outputs/`, `project1/records/` | Copied in commit `4c97da9`; identical to the local folder. Commit `4c97da9` records that the three-statement model and FCFF DCF reproduced the saved outputs byte for byte. |

**How the capstone uses it:** `system.py::run_costco()` runs Project 1's `fcff_dcf.py` unchanged. While it runs, the function points the model at a WACC file rebuilt from the shared rate and at a temporary output path.

**Added to `project1/data/` for the capstone** (commit `dbad044`; new, not reused):
- `COST_2026_10-K.md` and `COST_2026_10-K_cashflow_excerpt.md`;
- `source/cost-20260830.htm`, downloaded from SEC EDGAR;
- appended entries in `sources.md`.

## Reused from Project 2 (Meridian reserve), in `project2/`

| What | Where | Origin and check |
|---|---|---|
| Optimizer and mandate code (`lab13_mandate.py`, `portfolio_engine.py`, `pit_signal.py`), app, tests | `project2/` | Copied in commit `9d87eae` from the GitHub repo [Project-2-439](https://github.com/jackschlueter/Project-2-439) at commit `3a254d4` (2026-11-23), without `reference/`. Identical to that clone. |
| Data: `prices.csv`, the DGS10 ALFRED vintages `dgs10_2026-10-31.csv` and `dgs10_2026-11-03.csv`, data card, source notes | `project2/` | Same copy and check. |
| Project 2 documents and transcripts (`docs/`, `transcript-video-*.txt`) | `project2/` | Same copy. These are Project 2's own deliverables, not capstone deliverables. |

**How the capstone uses it:** `system.py::run_meridian()` calls Project 2's optimizer (`lab13_mandate.search`) unchanged. The shared rate is the 10-year sleeve's return in the Signal stress only. `shared_rate.py` reads the DGS10 vintage files in `project2/`.

## Reused from Lab 19

| What | Where | Origin and check |
|---|---|---|
| The idea of rejecting model output whose numbers do not appear in the source, and its number-token pattern | `ai/fcff_gap.py` (`NUMBER` pattern, used by `guard()`) | From `unsupported_numbers()` in `edgar.py` in the GitHub repo [Lab-19](https://github.com/jackschlueter/Lab-19) at commit `97ead6a`. The code comment at `ai/fcff_gap.py` line 42 credits it. The function itself was not copied. |

## Written new for the capstone

| Files | What they do | First commit |
|---|---|---|
| `config.json`, `config.py` | One decision date, rate observation date, vintage and rate for both components; the named experiment | `9d87eae`, `1f8e15b` |
| `shared_rate.py` | Reads DGS10 from a saved ALFRED vintage with a fingerprint check | `4c97da9` |
| `system.py` | Costco WACC rebuild, both component runs, cross-component check, AI reconciliation modes | `9d87eae` |
| `ai/fcff_gap.py` | Guarded AI review of the FCFF gap: `run_fcff_gap_review()`, `guard()`, `reconcile()`, `reconcile_saved_run()` | `ff8c619` |
| `app.py` | Streamlit app | `4c97da9` (skeleton), `0f26592` (four tabs) |
| `failure_demo.py` | Cross-component check on the original projects' rates | `e6ce5f1` |
| `test_shared_rate.py`, `test_system.py`, `test_ai_guard.py`, `test_app.py`, `test_failure_demo.py` | Tests | `4c97da9` to `e6ce5f1` |
| `tools/` | GenAI smoke test, SEC download, HTML-to-Markdown conversion, 10-K figure check, excerpt builder | `493488c`, `dbad044` |
| `records/` | Baseline, locked experiment, AI runs, analyst adjustment, failure demonstration | `9d87eae` to `e6ce5f1` |
| `docs/`, `README.md`, `CLAUDE.md`, `REUSE.md` | Documentation | various |

I wrote `records/locked_changed_input_prediction.md`; it was committed unchanged in `2f8c8d1`.

## Data sources and terms

| Source | Data | As-of / retrieval date | Saved location |
|---|---|---|---|
| FRED/ALFRED, series DGS10 (Federal Reserve H.15) | 10-year Treasury yield, 2026-10-31 and 2026-11-03 vintages | Both vintage CSVs downloaded 2026-11-17 (`project2/dgs10-data-card.md`) | `project2/dgs10_2026-10-31.csv`, `project2/dgs10_2026-11-03.csv`; copies read by the system in `data/` |
| SEC EDGAR | Costco FY2026 Form 10-K (`cost-20260830.htm`) | Downloaded 2026-12-09T21:35:53Z (`project1/data/sources.md`, entry S18a) | `project1/data/source/cost-20260830.htm`, converted to `project1/data/COST_2026_10-K.md` and `COST_2026_10-K_cashflow_excerpt.md` |
| StockAnalysis | Costco close, $989.11 | As of the 2026-10-16 close. The retrieval date is not recorded in the repo; Project 1 records first use it on 2026-10-19 (`project1/records/AI-use-log.md`). | `project1/data/market_inputs.json`, with the source URL |
| Yahoo Finance (Project 2) | SGOV, BND, VT, TIP monthly adjusted closes, Sep 2021–Sep 2026 | Downloaded 2026-10-20 (SGOV, BND, VT) and 2026-10-22 (TIP) (`project2/mandate-source.md`) | `project2/source/*_yahoo.json`, built into `project2/prices.csv` |

- Adjusted closes may be revised on a later download, so a new download may not match the saved files. ALFRED vintages can also be revised later (`project2/dgs10-data-card.md`).
- I have not independently reviewed each source's terms of use or redistribution terms. This repository states no terms for these sources.

## Unverified

- **Whether the local folder `../Jack Schlueter/` matches GitHub exactly: unverified.** The Project 1 scripts match the GitHub clone byte for byte, but the two have different folder layouts. Data, outputs and records were compared with the local folder only.
- **The local folder `../Project 2/` is not a git repository, so its contents were not compared with commit `3a254d4`: unverified.** `project2/` was compared with the GitHub clone only.
