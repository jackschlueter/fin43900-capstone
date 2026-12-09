# Submission manifest

Repository: https://github.com/jackschlueter/fin43900-capstone

## AI component

| Item | Value |
|---|---|
| Function | `ai/fcff_gap.py::run_fcff_gap_review()` |
| Guard | `ai/fcff_gap.py::guard()` — rejects the whole output unless it is valid JSON in the fixed schema and categories, every quote is a verbatim excerpt substring on its cited page, every number appears in the excerpt, and every page exists in the excerpt |
| Arithmetic | `ai/fcff_gap.py::reconcile()` — code sums verified amounts by category and computes the unexplained gap; the model does no arithmetic |
| Model | `gemma4:26b-a4b`, Purdue GenAI Studio, `https://genai.rcac.purdue.edu/api/chat/completions` |
| Input | `project1/data/COST_2026_10-K_cashflow_excerpt.md` (verbatim FY2026 10-K passages) |
| Run records | `records/ai_runs/<UTC timestamp>_attempt<N>_raw.txt`, `_guard.json`, and `_summary.json` for every run, passed or not |
| Tests | `test_ai_guard.py` (fabricated outputs; no API calls) |
| Key | `GENAI_API_KEY` from the environment or git-ignored `.env`; never printed or committed |
