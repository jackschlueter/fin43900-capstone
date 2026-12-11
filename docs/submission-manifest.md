# Submission manifest

Repository: <https://github.com/jackschlueter/fin43900-capstone>

## Deliverables

| Deliverable | Location |
|---|---|
| README | <https://github.com/jackschlueter/fin43900-capstone/blob/main/README.md> |
| Decision memo | <https://github.com/jackschlueter/fin43900-capstone/blob/main/docs/decision-memo.md> |
| Decision memo (PDF, same text) | <https://github.com/jackschlueter/fin43900-capstone/blob/main/docs/Decision-Memo.pdf> |
| Validation and AI-use doc | <https://github.com/jackschlueter/fin43900-capstone/blob/main/docs/validation-and-ai-use.md> |
| Validation and AI-use doc (PDF, same text) | <https://github.com/jackschlueter/fin43900-capstone/blob/main/docs/Validation-and-AI-Use.pdf> |
| AI-use log | <https://github.com/jackschlueter/fin43900-capstone/blob/main/docs/ai-use-log.md> |
| Reuse disclosure (REUSE.md) | <https://github.com/jackschlueter/fin43900-capstone/blob/main/REUSE.md> |
| Launch post | <https://github.com/jackschlueter/fin43900-capstone/blob/main/docs/launch-post.md> |
| Environment template (.env.example) | <https://github.com/jackschlueter/fin43900-capstone/blob/main/.env.example> |
| Video 1 | [FIN 439 Capstone Project Video 1](https://youtu.be/n9QXF5Hw72Y) |
| Video 1 transcript | <https://github.com/jackschlueter/fin43900-capstone/blob/main/docs/transcripts/transcript-video-1.txt> |
| Video 2 | [Fin 439 Capstone Project Video 2](https://youtu.be/EaTUXq_363Y) |
| Video 2 transcript | <https://github.com/jackschlueter/fin43900-capstone/blob/main/docs/transcripts/transcript-video-2.txt> |
| Video 3 | [Fin 439 Capstone Project Video 3](https://youtu.be/Q0ZAu1bS67E) |
| Video 3 transcript | <https://github.com/jackschlueter/fin43900-capstone/blob/main/docs/transcripts/transcript-video-3.txt> |

## Videos

Videos are on YouTube; transcripts live under `docs/transcripts/` so they do not collide with Project 2's `project2/transcript-video-*.txt`.

| Field | Video 1 | Video 2 | Video 3 |
|---|---|---|---|
| Title | FIN 439 Capstone Project Video 1 | Fin 439 Capstone Project Video 2 | Fin 439 Capstone Project Video 3 |
| YouTube link | https://youtu.be/n9QXF5Hw72Y | https://youtu.be/EaTUXq_363Y | https://youtu.be/Q0ZAu1bS67E |
| Duration | 3:29 | 6:35 | 4:23 |
| Timestamp index | 0:00 AI tools and disclosure; 0:25 education statement; 0:44 how the system joins Projects 1 and 2; 1:07 how I directed the AI and the CLAUDE.md rules; 1:48 phases, review log and fresh-clone findings; 2:16 challenge and correction case (tax item); 2:59 where AI helped and where it struggled | 0:00 AI disclosure; 0:25 education statement; 0:40 shared rate and config.json; 1:03 reused vs new; 1:19 Costco FCFF DCF and WACC; 1:59 Meridian optimizer; 2:32 AI component and FCFF gap; 3:14 guard and saved-run mode; 3:59 December 9 run results; 4:18 analyst correction; 4:48 locked prediction and score; 5:19 cross-component test and failure demo; 6:04 tests, fresh clone and limits | 0:00 AI disclosure; 0:25 education statement; 0:35 live system and shared rate; 0:53 Costco value; 1:06 Meridian base portfolio; 1:36 changed-input run and prediction; 2:13 portfolio action: PILOT; 2:39 system verdict: REVISE; 3:07 what the system cannot establish; 3:54 conditions and committee asks |
| Visibility (Unlisted or Public) | Unlisted | Unlisted | Unlisted |
| Confirmed viewable while logged out (date checked) | 2026-12-10 (link resolves with no login) | 2026-12-10 (link resolves with no login) | 2026-12-10 (link resolves with no login) |
| Transcript | <https://github.com/jackschlueter/fin43900-capstone/blob/main/docs/transcripts/transcript-video-1.txt> | <https://github.com/jackschlueter/fin43900-capstone/blob/main/docs/transcripts/transcript-video-2.txt> | <https://github.com/jackschlueter/fin43900-capstone/blob/main/docs/transcripts/transcript-video-3.txt> |

## Frozen files at submission

Final content commit: `1ec75ef50afabb2ea882fbdf1da68e8f4a063a16` (2026-12-10). The only later commit records this hash and ticks the checklist below; it changes no other file.

Each file below was confirmed present at that commit.

- [x] `README.md`
- [x] `REUSE.md`
- [x] `docs/decision-memo.md`
- [x] `docs/validation-and-ai-use.md`
- [x] `docs/Decision-Memo.pdf`, `docs/Validation-and-AI-Use.pdf` (rendered from the .md files; no wording changed)
- [x] `.env.example`
- [x] `docs/ai-use-log.md`
- [x] `docs/launch-post.md`
- [x] `docs/submission-manifest.md`
- [x] `docs/transcripts/transcript-video-1.txt`
- [x] `docs/transcripts/transcript-video-2.txt`
- [x] `docs/transcripts/transcript-video-3.txt`
- [x] `records/visible_output.md`
- [x] `records/baseline_2026-10-16/`
- [x] `records/experiment_rate_2026-11-02/`
- [x] `records/locked_changed_input_prediction.md`
- [x] `records/cross_component_failure_demo.md`
- [x] `records/ai_runs/`
- [x] `records/analyst_adjustments.json`
- [x] `config.json`, `config.py`, `shared_rate.py`, `system.py`, `failure_demo.py`, `app.py`, `ai/fcff_gap.py`
- [x] Tests: `test_shared_rate.py`, `test_system.py`, `test_ai_guard.py`, `test_app.py`, `test_failure_demo.py`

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
