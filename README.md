# Capstone — Costco × Meridian committee system

<!-- Requirement 7 statements. Confirm the wording against the brief before submission. -->
**AI Use Disclosure:** I used Claude Code to help build and test this system and draft its documentation. I reviewed the outputs, evaluated the financial assumptions, interpreted the results, and take responsibility for the analysis and the committee recommendation.

**Education, not investment advice.** This is an academic project using course-provided and dated public inputs. Its results are for educational purposes only and should not be relied upon for actual investment decisions.

## Status

Skeleton only. The design choice is still open: a COST position test, or the shared-rate link with an equity-sleeve action. Built so far, and useful either way:

- `shared_rate.py` — one 10-year Treasury rate (DGS10, saved ALFRED vintage) for both halves, refusing any vintage published after the decision date.
- `app.py` — Streamlit skeleton with the shared rate wired and placeholder tabs.

Project 1 used **5.09%** (DGS10 on 2026-10-16) in Costco's WACC. Project 2's signal used **4.98%** (2026-10-29, 2026-10-31 vintage). They are the same series at different dates; the system must pick one decision date.

## Run

```bash
python3 -m venv .venv && source .venv/bin/activate
python -m pip install -r requirements.txt
python -m unittest -v test_shared_rate.py
python -m streamlit run app.py
```
