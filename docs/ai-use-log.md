# AI-use log

## Models and tools

| Use | Tool / model | Endpoint | Status |
|---|---|---|---|
| Build assistant | Claude Code (Claude Opus 5.5, `claude-opus-5-5`) | — | In use from 2026-12-08 |
| System's AI component | Purdue GenAI Studio, model `gemma4:26b-a4b` | `https://genai.rcac.purdue.edu/api/chat/completions` | Not built; waits for Phase 4. Key read from `GENAI_API_KEY` in `.env` (git-ignored). |

## Log

- 2026-12-08 — Claude Code built the skeleton: `shared_rate.py`, `test_shared_rate.py`, `app.py`, README stub and CLAUDE.md guardrails. No changed-input experiment run.

## Phase 4c — analyst adjustment to the FCFF gap reconciliation (2026-12-09)

- **What AI did (Claude Code):** added `records/analyst_adjustments.json` with one entry, using Jack's reason text verbatim. It targets the guard-verified `tax` item from run `20261209T214254Z` (AI amount $83M), with method `provision_vs_forecast_rate`. Extended `reconcile()` in `ai/fcff_gap.py` to compute the adjusted amount in code as forecast tax rate × FY2026 pretax income − FY2026 tax provision, read from `COST_FY2026_forecast_assumptions.json` and `COST_FY2026_reported_inputs.json` (0.25 × 12,251 − 3,025 = 37.75). The status shows the original AI amount, the adjusted amount, the reason, and the totals before and after adjustment. A missing, duplicate or mismatched target fails loudly. Added 7 tests to `test_ai_guard.py`, including one that the saved AI output files are never modified. Wrote `records/ai_runs/20261209T214254Z_reconciliation.json` from the saved guard result, with no new model call.
- **What AI did not change:** the model call, the prompt, the guard, and the saved raw output, guard and summary files for run `20261209T214254Z`.
- **Who decided the adjustment:** Jack Schlueter challenged the model's $83M tax item and specified the method and reason.
- **Result (code arithmetic):** before adjustment, verified items net to $1,869.00M with $1,617.62M of the $3,486.62M gap not accounted for. After adjustment, $1,823.75M and $1,662.87M. The gap is not resolved.

**Review (Jack Schlueter, date):** 

**Accepted / changed / rejected, and why:** 
