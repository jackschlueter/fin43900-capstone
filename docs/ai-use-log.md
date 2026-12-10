# AI-use log

## Models and tools

| Use | Tool / model | Endpoint | Status |
|---|---|---|---|
| Build assistant | Claude Code (Claude Opus 5.5, `claude-opus-5-5`) | — | In use from 2026-12-08 to 2026-12-10 |
| Explaining concepts, planning the build, drafting prompts for Claude Code, reviewing my drafts | Claude chat; model and version not recorded | — | Used throughout the capstone; individual session dates not recorded. Repo work ran 2026-12-08 to 2026-12-10. |
| System's AI component | Purdue GenAI Studio, model `gemma4:26b-a4b` | `https://genai.rcac.purdue.edu/api/chat/completions` | Built in Phase 4b: `ai/fcff_gap.py::run_fcff_gap_review()` (model call), `guard()` (verification), `reconcile()` and `reconcile_saved_run()` (code arithmetic and analyst adjustments). Smoke test: `tools/ai_smoke_test.py`. Key read from `GENAI_API_KEY` in the environment or git-ignored `.env`; needed only for a live call. |

Prompt for the GenAI Studio call: `ai/fcff_gap.py`, `build_messages()`.


I used Claude chat throughout the project to help explain financial and technical concepts, plan the build, and develop the prompts I gave Claude Code. I also used it to review my drafts and provide feedback on my reasoning, explanations, and documentation. The analysis, final decisions, and written deliverables are my own.

## Log

- 2026-12-08 — Claude Code built the skeleton: `shared_rate.py`, `test_shared_rate.py`, `app.py`, README stub and CLAUDE.md guardrails. No changed-input experiment run.

## Phase 2 — shared-rate link and 2026-10-16 baseline (2026-12-08)

- **Decided by me:** the system is the shared-rate link (no COST position, no mandate test on Costco). Decision date 2026-10-16. The 5.09% rate feeds Meridian's Signal stress only; Meridian's base case keeps its 4.30% training return. 5.09% is the system baseline, not an experiment.
- **What AI did (Claude Code):** listed every place each project reads or hardcodes a rate. Built `config.json` and `config.py` (one decision date and one DGS10 rate, read from the saved 2026-11-03 ALFRED vintage), `system.py` (rebuilds Costco's low/base/high WACC from the shared rate and runs Project 1's DCF unchanged; runs Meridian's base case and Signal stress), and `test_system.py` (a cross-component check that fails if the components used different dates, vintages or rates). Copied Project 2 into `project2/`. Rounded the rebuilt WACC to the 9 decimals Project 1 saved; at full precision one output line (PV terminal value) differed by $0.01. Ran the baseline and saved `records/baseline_2026-10-16/`; Costco's output is byte-identical to Project 1's saved output. Wrote `records/costco_active_base_note.md` ($365.52 active base; $303.55 superseded terminal-method value). Commit `9d87eae`.
- **Follow-up (commit `1f8e15b`):** added `rate_observation_date` and the single named experiment `rate_2026-11-02`, with stub-only tests. Regenerated the baseline record at 5.09%; only field names changed.
- **Disclosed:** the saved vintage file is later than the decision date. The 2026-10-16 value is 5.09% in both saved vintages, and no value differs on their common dates.

**Review (Jack Schlueter, 2026-12-10), accepted / changed / rejected, and why:** I accepted the baseline results because Costco's $365.52 valuation and Meridian's 6.51% expected return matched what I expected from my earlier projects. I chose to have the shared Treasury rate affect only Meridian's Signal stress row rather than its base case, and I decided against including Costco as a portfolio position because it falls outside Meridian's mandate. I accepted the November 3 data vintage for this academic project but kept the timing limitation disclosed because I cannot prove that the data was available on the October 16 decision date.

## Phase 3 — locked changed-input experiment (2026-12-08)

- **Prediction:** written by me without AI (Claude reviewed my arithmetic and formatted my text, as the file states). Committed verbatim as `records/locked_changed_input_prediction.md`, commit `2f8c8d1`, 16:40:24 −05:00, and pushed before the run.
- **What AI did (Claude Code):** after I confirmed, ran the named experiment once (rate observed 2026-11-02, 4.91%, 2026-11-03 vintage; every other input at its 2026-10-16 value). Restored `config.json` to the baseline immediately afterwards. Scored the saved output mechanically against the prediction's hit/miss table with no interpretation, and saved `records/experiment_rate_2026-11-02/` including `score.md`. Commit `3e91a01`, 16:42:23 −05:00. Did not edit the prediction file.
- **Result:** 8 of 8 hit. Costco WACC 8.3307%, base value $377.29; Meridian Signal stress 5/40/0/55; Meridian base case unchanged at 0/20/25/55.

**Review (Jack Schlueter, 2026-12-10), accepted / changed / rejected, and why:** I checked that my prediction was committed and pushed before the experiment was run, and I reviewed the saved scoring against my original hit/miss criteria. I required Claude Code to wait until my prediction was committed and accepted a single run with mechanical scoring because I wanted to prevent any adjustments to my prediction based on the results. Although I got eight out of eight hits, I did not treat this as proof that the system was fully validated because it was only one experiment, and I had already seen previous model outputs, meaning it was not a blind test.

## Phase 4a — bundle the FY2026 10-K text (2026-12-09)

- **What AI did (Claude Code):** wrote `tools/ai_smoke_test.py` (model list plus one chat call; PASS, commit `493488c`). Downloaded Costco's FY2026 10-K from SEC EDGAR with the User-Agent from `SEC_USER_AGENT` (`tools/fetch_sec.py`), converted it to `project1/data/COST_2026_10-K.md` (`tools/edgar_html_to_md.py`), and built the verbatim excerpt `project1/data/COST_2026_10-K_cashflow_excerpt.md` (`tools/build_cashflow_excerpt.py`). Appended the URL, download time and SHA-256 to `project1/data/sources.md`. `tools/check_10k_figures.py` found all 85 figures in `COST_FY2026_reported_inputs.json` as printed; the debt-maturity table cited as page 52 is on page 53 (recorded; JSON unchanged). Commit `dbad044`.
- **Corrected during the work:** the first conversion split two words, and two excerpt labels used the wrong note numbers. Both were fixed before the commit.

**Review (Jack Schlueter, 2026-12-10), accepted / changed / rejected, and why:** I accepted using the converted 10-K text as the source for the AI review because all 85 reported financial figures were verified against the original filing. I later reviewed page 28 and Note 8 on page 58 myself when correcting the AI's interpretation of Costco's tax benefits. I accepted leaving the debt-maturity table's page reference unchanged because the discrepancy between pages 52 and 53 was documented and did not affect the financial figures used in my model.

## Phase 4b — guarded AI review of the FCFF gap (2026-12-09)

- **What AI did (Claude Code):** built `ai/fcff_gap.py`. `run_fcff_gap_review()` asks `gemma4:26b-a4b` for excerpt items that could explain FY2026 actual FCFF ($9,491.20M) exceeding the FY2027 forecast ($6,004.58M). `guard()` rejects the whole output unless the JSON schema and categories are valid, every quote is verbatim and on its cited page, every number appears in the excerpt (Lab 19 token pattern), and every page exists. `reconcile()` does all arithmetic in code. Added 17 guard tests with fabricated outputs; they make no API calls. Commit `ff8c619`.
- **What the model (gemma4:26b-a4b) did:** first real call, run `20261209T214254Z`; the guard passed on attempt 1. It returned 4 items: IEEPA tariff refunds $184M (one_off), discrete tax benefits $83M (tax), accounts payable $2,755M and merchandise inventories $1,153M (working_capital_timing). Code: net $1,869.00M; $1,617.62M of the $3,486.62M gap not accounted for. Raw output, guard result and summary saved in `records/ai_runs/`.

**Review (Jack Schlueter, 2026-12-10), accepted / changed / rejected, and why:** I reviewed the four items returned by the AI and took a closer look at the tax benefit because I wanted to understand how it related to the tax rate used in my forecast. I challenged the $83 million tax item and left the tariff refund and working-capital items unchanged, although I did not consider them fully validated explanations of the gap. I accepted the design of having the AI identify potential explanations while the code verifies the source evidence and performs the calculations. Just because an item passes the guard does not mean it is financially relevant, which is why I believe my own review is necessary before accepting the results.

## Phase 4c — analyst adjustment to the FCFF gap reconciliation (2026-12-09)

- **What AI did (Claude Code):** added `records/analyst_adjustments.json` with one entry, using my reason text verbatim. It targets the guard-verified `tax` item from run `20261209T214254Z` (AI amount $83M), with method `provision_vs_forecast_rate`. Extended `reconcile()` in `ai/fcff_gap.py` to compute the adjusted amount in code as forecast tax rate × FY2026 pretax income − FY2026 tax provision, read from `COST_FY2026_forecast_assumptions.json` and `COST_FY2026_reported_inputs.json` (0.25 × 12,251 − 3,025 = 37.75). The status shows the original AI amount, the adjusted amount, the reason, and the totals before and after adjustment. A missing, duplicate or mismatched target fails loudly. Added 7 tests to `test_ai_guard.py`, including one that the saved AI output files are never modified. Wrote `records/ai_runs/20261209T214254Z_reconciliation.json` from the saved guard result, with no new model call.
- **What AI did not change:** the model call, the prompt, the guard, and the saved raw output, guard and summary files for run `20261209T214254Z`.
- **Who decided the adjustment:** I challenged the model's $83M tax item and specified the method and reason.
- **Result (code arithmetic):** before adjustment, verified items net to $1,869.00M with $1,617.62M of the $3,486.62M gap not accounted for. After adjustment, $1,823.75M and $1,662.87M. The gap is not resolved.

**Review (Jack Schlueter, 2026-12-10), accepted / changed / rejected, and why:** I compared the four figures displayed in the application against the saved records and confirmed that they matched, with all calculations performed in code. I replaced the AI's $83 million tax benefit with $37.75 million because I determined that the net tax provision difference was more comparable to the tax assumptions used in my forecast, as explained in my validation document. I accepted the implementation because it incorporates my correction without modifying the original AI output or guard results, preserving a record of what the AI initially produced. However, I recognize that the FCFF gap remains unresolved, with $1,662.87 million still unaccounted for after my adjustment.

## Later Claude Code work after Phase 4c (2026-12-09 to 2026-12-10)

- **Tool and model:** Claude Code (Claude Opus 5.5).
- **What AI did (Claude Code):**
  - Phase 5a wiring: saved-mode FCFF reconciliation in `system.py` (no key needed), optional `--live-ai`, the four app tabs with the opening statements, and the AI-use log catch-up. Commit `0f26592`, 2026-12-09.
  - `reconcile_saved_run()` re-runs `guard()` on the saved raw output against the current excerpt every time and fails loudly if it rejects; tamper tests added. Commit `ab648b3`, 2026-12-09.
  - App polish: number formatting, wrapped quote column, "guard re-run: PASSED" label. Commit `94f8ad0`, 2026-12-09.
  - Failure demonstration: `failure_demo.py`, its test, the app section and `records/cross_component_failure_demo.md`. Commit `e6ce5f1`, 2026-12-09.
  - Copied my opening statements from the memo into the README and app, wrote `REUSE.md`, and linked the manifest to GitHub. Commit `1bbac48`, 2026-12-09.
  - Formatted my validation text as `docs/validation-and-ai-use.md` (headings, bullets, GitHub links; no word changes). Commit `c492f01`, 2026-12-10.
  - Created the launch post file with the title and my two statements, and later committed my text with the manifest link. Commit `db6b793`, 2026-12-10.
  - `records/visible_output.md`, the manifest video fields and frozen-file checklist, and the README first-run notes. Commit `b5ae505`, 2026-12-10.
  - Made `failure_demo.py` print only by default, with `--write-record` to write the record; tests and README updated. Commit `2e42584`, 2026-12-10.
  - Committed my committee-ask text in the decision memo without editing it. Commits `a8fa1cb` and `4111f80`, 2026-12-10.

**Review (Jack Schlueter, 2026-12-10):** I reviewed Claude Code's later work by having it run tests, perform fresh-clone runs, and check my documentation against the original sources. The fresh-clone runs revealed two issues, and I decided to add an Enter-key note to the README instead of changing the run command and make the failure demonstration non-destructive so it would not overwrite the committed record. I also accepted feedback on three wordings in my launch post and tightened my committee ask after Claude Code identified that my Treasury vintage requirement was less specific than my reversal trigger. I accepted the final implementation because the tests and verification checks provided evidence that the system worked as intended, rather than simply trusting the AI's responses. My recommendations, predictions, and reflections remained my own, and I required Claude Code to preserve my approved wording and opening statements when formatting and committing the documents.

