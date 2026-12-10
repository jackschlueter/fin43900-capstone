# Submission manifest

Repository: <https://github.com/jackschlueter/fin43900-capstone>

## Deliverables

| Deliverable | Location |
|---|---|
| README | <https://github.com/jackschlueter/fin43900-capstone/blob/main/README.md> |
| Decision memo | <https://github.com/jackschlueter/fin43900-capstone/blob/main/docs/decision-memo.md> |
| Validation and AI-use doc | <https://github.com/jackschlueter/fin43900-capstone/blob/main/docs/validation-and-ai-use.md> |
| AI-use log | <https://github.com/jackschlueter/fin43900-capstone/blob/main/docs/ai-use-log.md> |
| Reuse disclosure (REUSE.md) | <https://github.com/jackschlueter/fin43900-capstone/blob/main/REUSE.md> |
| Launch post | <https://github.com/jackschlueter/fin43900-capstone/blob/main/docs/launch-post.md> |
| Video 1 | TBD |
| Video 1 transcript | TBD |
| Video 2 | TBD |
| Video 2 transcript | TBD |
| Video 3 | TBD |
| Video 3 transcript | TBD |

## AI component

| Item | Location and description |
|---|---|
| Model call | `ai/fcff_gap.py::run_fcff_gap_review()`: <https://github.com/jackschlueter/fin43900-capstone/blob/main/ai/fcff_gap.py> |
| Guard | `ai/fcff_gap.py::guard()`: <https://github.com/jackschlueter/fin43900-capstone/blob/main/ai/fcff_gap.py>. It rejects the whole output unless it is valid JSON in the fixed schema and categories, every quote is a verbatim excerpt substring on its cited page, every number appears in the excerpt, and every page exists in the excerpt. |
| Arithmetic | `ai/fcff_gap.py::reconcile()`: <https://github.com/jackschlueter/fin43900-capstone/blob/main/ai/fcff_gap.py>. Code sums verified amounts by category, applies the recorded analyst adjustment and computes the unexplained gap; the model does no arithmetic. |
| Saved-run reconciliation (system default) | `ai/fcff_gap.py::reconcile_saved_run()`: <https://github.com/jackschlueter/fin43900-capstone/blob/main/ai/fcff_gap.py>. Re-runs `guard()` on the saved raw output against the current excerpt every time, fails loudly if it rejects, then calls `reconcile()`. No API call. |
| Model | `gemma4:26b-a4b`, Purdue GenAI Studio (API endpoint `https://genai.rcac.purdue.edu/api/chat/completions`) |
| Input | <https://github.com/jackschlueter/fin43900-capstone/blob/main/project1/data/COST_2026_10-K_cashflow_excerpt.md> (verbatim FY2026 10-K passages) |
| Run records | <https://github.com/jackschlueter/fin43900-capstone/tree/main/records/ai_runs> (`<UTC timestamp>_attempt<N>_raw.txt`, `_guard.json` and `_summary.json` for every run, passed or not) |
| Analyst adjustment | <https://github.com/jackschlueter/fin43900-capstone/blob/main/records/analyst_adjustments.json> |
| Tests | <https://github.com/jackschlueter/fin43900-capstone/blob/main/test_ai_guard.py> (fabricated outputs and tampered temp copies; no API calls) |
| Key | `GENAI_API_KEY` from the environment or the git-ignored `.env`; needed only for `python system.py --live-ai`. Never printed or committed. |
