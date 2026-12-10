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
| Video 1 transcript | TBD (planned path: `docs/transcripts/transcript-video-1.txt`) |
| Video 2 | TBD |
| Video 2 transcript | TBD (planned path: `docs/transcripts/transcript-video-2.txt`) |
| Video 3 | TBD |
| Video 3 transcript | TBD (planned path: `docs/transcripts/transcript-video-3.txt`) |

## Videos

Fill in after recording. Videos are on YouTube; transcripts live under `docs/transcripts/` so they do not collide with Project 2's `project2/transcript-video-*.txt`.

| Field | Video 1 | Video 2 | Video 3 |
|---|---|---|---|
| Title | TBD | TBD | TBD |
| YouTube link | TBD | TBD | TBD |
| Duration | TBD | TBD | TBD |
| Timestamp index | TBD | TBD | TBD |
| Visibility (Unlisted or Public) | TBD | TBD | TBD |
| Confirmed viewable while logged out (date checked) | TBD | TBD | TBD |
| Transcript (planned path) | `docs/transcripts/transcript-video-1.txt` | `docs/transcripts/transcript-video-2.txt` | `docs/transcripts/transcript-video-3.txt` |

## Frozen files at submission

Final commit hash: TBD

Check each file at the final commit before submitting.

- [ ] `README.md`
- [ ] `REUSE.md`
- [ ] `docs/decision-memo.md`
- [ ] `docs/validation-and-ai-use.md`
- [ ] `docs/ai-use-log.md`
- [ ] `docs/launch-post.md`
- [ ] `docs/submission-manifest.md`
- [ ] `docs/transcripts/transcript-video-1.txt` (TBD)
- [ ] `docs/transcripts/transcript-video-2.txt` (TBD)
- [ ] `docs/transcripts/transcript-video-3.txt` (TBD)
- [ ] `records/visible_output.md`
- [ ] `records/baseline_2026-10-16/`
- [ ] `records/experiment_rate_2026-11-02/`
- [ ] `records/locked_changed_input_prediction.md`
- [ ] `records/cross_component_failure_demo.md`
- [ ] `records/ai_runs/`
- [ ] `records/analyst_adjustments.json`
- [ ] `config.json`, `config.py`, `shared_rate.py`, `system.py`, `failure_demo.py`, `app.py`, `ai/fcff_gap.py`
- [ ] Tests: `test_shared_rate.py`, `test_system.py`, `test_ai_guard.py`, `test_app.py`, `test_failure_demo.py`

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
