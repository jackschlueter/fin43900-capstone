# Capstone — Costco × Meridian committee system

<!-- Requirement 7 statements. Confirm the wording against the brief before submission. -->
**AI use.** I used Claude Code (Claude Opus 5.5) to build and test this system's code and to draft its documentation, and Purdue GenAI Studio (model `gemma4:26b-a4b`) to list 10-K items that could explain the FCFF gap, every item checked by a code guard before use. The analysis, the judgments and the committee decision are mine. Details: [docs/ai-use-log.md](docs/ai-use-log.md).

**Education, not investment advice.** This is an academic project using course-provided and dated public inputs. Its results are for educational purposes only and should not be relied upon for actual investment decisions.

## What the system does

One 10-year Treasury rate (DGS10, 5.09% on the 2026-10-16 decision date, from a saved ALFRED vintage) feeds both components through `config.json`:

- **Costco (Project 1):** the rate rebuilds the cost of equity and the cost of debt for the low/base/high WACC; Project 1's FCFF DCF runs unchanged.
- **Meridian (Project 2):** the rate is the 10-year sleeve's return in the Signal stress; the base case keeps its 4.30% training return.
- A cross-component check fails loudly if the two components used different dates, vintages or rates.
- **Locked experiment:** 5.09% → 4.91% (2026-11-02), predicted and committed before a single run (`records/locked_changed_input_prediction.md`, `records/experiment_rate_2026-11-02/`).
- **FCFF reconciliation:** a guarded AI review (`ai/fcff_gap.py`) lists 10-K items that could explain FY2026 actual FCFF exceeding the FY2027 forecast; code verifies every quote, number and page, does all arithmetic, and applies the recorded analyst adjustment (`records/analyst_adjustments.json`). The gap is not resolved.

## Run

Python 3.12 or later. No API key is needed.

```bash
python3 -m venv .venv && source .venv/bin/activate
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

Command line and tests:

```bash
python system.py              # baseline at the config rate + FCFF reconciliation from the saved AI run
python system.py --live-ai    # optional: new guarded model call; needs GENAI_API_KEY in the environment or .env
python -m unittest test_shared_rate.py test_system.py test_ai_guard.py test_app.py test_failure_demo.py
python failure_demo.py        # cross-component check on the original projects' rates (expected FAIL)
```

See [docs/submission-manifest.md](docs/submission-manifest.md) for the AI component and [CLAUDE.md](CLAUDE.md) for the rules the build followed.
