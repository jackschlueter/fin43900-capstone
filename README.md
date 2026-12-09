# Capstone — Costco × Meridian committee system

I used Claude Code (Claude Opus 5.5) to build and test the code and draft documentation. I also used Claude chat to help explain concepts, review my drafts, and provide feedback throughout the project. I used GenAI Studio's `gemma4:26b-a4b` to identify items in Costco's 10-K excerpt that could explain the FCFF gap, with a code-based guard checking each item before use. The analysis, judgments, and committee decision are mine.

Education, not investment advice. This is an academic project using course-provided and dated public inputs. Its results are for educational purposes only and should not be relied upon for actual investment decisions.

## What the system does

One 10-year Treasury rate (DGS10, 5.09% on the 2026-10-16 decision date, from a saved ALFRED vintage) feeds both components through `config.json`:

- **Costco (Project 1):** the rate rebuilds the cost of equity and the cost of debt for the low/base/high WACC; Project 1's FCFF DCF runs unchanged.
- **Meridian (Project 2):** the rate is the 10-year sleeve's return in the Signal stress; the base case keeps its 4.30% training return.
- **Baseline:** both components at 5.09% (2026-10-16); record in `records/baseline_2026-10-16/`.
- A cross-component check fails loudly if the two components used different dates, vintages or rates.
- **Failure demonstration:** the same check, applied to the rates the two original projects actually used (Costco 5.09% observed 2026-10-16; Meridian 4.98% observed 2026-10-29 from the 2026-10-31 vintage), fails with five reasons; record in `records/cross_component_failure_demo.md`.
- **Locked experiment:** 5.09% → 4.91% (2026-11-02), predicted and committed before a single run (`records/locked_changed_input_prediction.md`, `records/experiment_rate_2026-11-02/`).
- **FCFF reconciliation:** a guarded AI review (`ai/fcff_gap.py`) lists 10-K items that could explain FY2026 actual FCFF exceeding the FY2027 forecast; code verifies every quote, number and page, does all arithmetic, and applies the recorded analyst adjustment (`records/analyst_adjustments.json`). The gap is not resolved.

## Run

Tested on Python 3.14. No API key is needed.

```bash
git clone https://github.com/jackschlueter/fin43900-capstone
cd fin43900-capstone
python3 -m venv .venv && source .venv/bin/activate
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

The app opens at http://localhost:8501.

Command line and tests:

```bash
python system.py              # baseline at the config rate + FCFF reconciliation from the saved AI run
python system.py --live-ai    # optional: new guarded model call; needs GENAI_API_KEY in the environment or .env
python -m unittest test_shared_rate.py test_system.py test_ai_guard.py test_app.py test_failure_demo.py
python failure_demo.py        # cross-component check on the original projects' rates (expected FAIL)
```

See [docs/submission-manifest.md](docs/submission-manifest.md) for the AI component and [CLAUDE.md](CLAUDE.md) for the rules the build followed.
