"""FIN 43900 capstone: Costco x Meridian shared-rate system.

    python -m streamlit run app.py

Needs no API key: the baseline is recomputed at the 2026-10-16 rate, the locked
experiment and the AI run are read from their saved records.
"""

import json
import tempfile
from pathlib import Path

import pandas as pd
import streamlit as st

from config import load_rate
from failure_demo import SOURCES, run_demo
from system import check_consistency, run_reconciliation, run_system

ROOT = Path(__file__).resolve().parent
# Opening statements, copied word for word from docs/decision-memo.md.
STATEMENTS = (
    "I used Claude Code (Claude Opus 5.5) to build and test the code and draft documentation. I also used Claude chat to help explain concepts, review my drafts, and provide feedback throughout the project. I used GenAI Studio's `gemma4:26b-a4b` to identify items in Costco's 10-K excerpt that could explain the FCFF gap, with a code-based guard checking each item before use. The analysis, judgments, and committee decision are mine."
    "\n\n"
    'Education, not investment advice. This is an academic project using course-provided and dated public inputs. Its results are for educational purposes only and should not be relied upon for actual investment decisions.'
)
RECORDS = ROOT / "records"
EXPERIMENT_DIR = RECORDS / "experiment_rate_2026-11-02"

st.set_page_config(page_title="Costco Meridian Rate Link", layout="wide")
st.title("Costco × Meridian: shared-rate committee system")
st.markdown(STATEMENTS)


def money(value):
    return "—" if value is None else f"{value:,.2f}"


def weights_text(weights):
    return "/".join(f"{w * 100:.0f}" for w in weights)


def mix_rows(meridian):
    rows = []
    for label, key in (("Base case (4.30% training 10-year return)", "base_case"),
                       (f"Signal stress (10-year = {meridian['rate']:.2%})", "signal_stress")):
        m = meridian[key]
        rows.append({"Run": label, "Bills/10-yr/IG/Equity": weights_text(m["weights"]),
                     "Return": f"{m['return']:.2%}", "Volatility": f"{m['volatility']:.2%}",
                     "95% loss": f"{m['loss95']:.2%}", "Reserve": f"{m['reserve']:.0%}"})
    return pd.DataFrame(rows)


@st.cache_data
def baseline():
    rate = load_rate()
    if rate["experiment"] is not None:
        raise RuntimeError("config.json is set to an experiment; the app shows the baseline only.")
    with tempfile.TemporaryDirectory() as tmp:
        return run_system(rate, Path(tmp))


@st.cache_data
def reconciliation():
    return run_reconciliation("saved")


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


base_tab, link_tab, experiment_tab, fcff_tab = st.tabs(
    ["Baseline", "Rate link and cross-check", "Locked experiment", "FCFF reconciliation"])

result = baseline()
config, costco, meridian = result["config"], result["costco"], result["meridian"]

with base_tab:
    st.subheader(f"Baseline: 10-year Treasury {config['yield_pct']:.2f}% on {config['rate_observation_date']}")
    a, b, c = st.columns(3)
    a.metric("Decision date", config["decision_date"])
    b.metric("DGS10 yield", f"{config['yield_pct']:.2f}%")
    c.metric("ALFRED vintage", config["vintage"])
    st.markdown("**Costco FCFF DCF** (Project 1 model, unchanged; WACC rebuilt from the shared rate)")
    left, right = st.columns(2)
    left.dataframe(pd.DataFrame([
        {"Beta case": case, "WACC": f"{costco['wacc'][key]:.4%}"}
        for case, key in (("low (raw weekly)", "wacc_low_beta"), ("base (adjusted weekly)", "wacc_base"),
                          ("high (raw monthly)", "wacc_high_beta"))]), hide_index=True)
    right.dataframe(pd.DataFrame([
        {"Terminal RONIC case": case, "Value per share (base WACC)": f"${costco['value_per_share'][case]:,.2f}"}
        for case in ("low", "base", "high")]), hide_index=True)
    st.caption(f"Active base: base RONIC (25%) at base WACC. Model checks: {costco['checks']}.")
    st.markdown("**Meridian reserve** (Project 2 optimizer, unchanged)")
    st.dataframe(mix_rows(meridian), hide_index=True)

with link_tab:
    st.subheader("One rate, two components")
    st.dataframe(pd.DataFrame([
        {"Component": "Costco (Project 1)", "Where the rate enters":
            "Cost of equity = rate + beta × 4.20% ERP; pretax cost of debt = rate + 0.61% AA spread; "
            "low/base/high WACC", "Rate used": f"{costco['rate']:.2%}",
         "Observed": costco["rate_observation_date"], "Vintage": costco["vintage"]},
        {"Component": "Meridian (Project 2)", "Where the rate enters":
            "10-year sleeve return in the Signal stress only; base case keeps the 4.30% training return",
         "Rate used": f"{meridian['rate']:.2%}", "Observed": meridian["rate_observation_date"],
         "Vintage": meridian["vintage"]}]), hide_index=True)
    try:
        check_consistency(result)
    except (AssertionError, ValueError) as err:
        st.error(f"Cross-component check: FAIL. {err}")
    else:
        st.success("Cross-component check: PASS. Both components used the config's decision date, "
                   "rate observation date, vintage and rate.")
    st.caption(read_json(ROOT / "config.json")["note"])

    st.markdown("#### Failure demonstration")
    st.write("The same cross-component check, applied to the rates the two original projects actually used, "
             "against this system's config. No model is run. The check stops at the first mismatch, so it is run "
             "again after each failure with only the reported field set to the config value; every reason below "
             "is the check's own message. Record: `records/cross_component_failure_demo.md`.")
    demo = run_demo()
    st.dataframe(pd.DataFrame([
        {"Original project": name, "Decision date": i["decision_date"], "Rate observed": i["rate_observation_date"],
         "Vintage": i["vintage"], "Rate": f"{i['rate']:.2%}", "Source": SOURCES[name]}
        for name, i in demo["inputs"].items()]), hide_index=True)
    st.error(f"Cross-component check: {demo['verdict']}\n\n" +
             "\n".join(f"{n}. {r}" for n, r in enumerate(demo["reasons"], 1)))

with experiment_tab:
    st.subheader("Locked experiment: 10-year yield 5.09% (2026-10-16) → 4.91% (2026-11-02)")
    st.write("Prediction committed `2f8c8d1` (2026-12-08 16:40:24 −05:00) before the single run, committed "
             "`3e91a01` (16:42:23). Read from the saved records; the app does not rerun the experiment.")
    exp = read_json(EXPERIMENT_DIR / "system_output.json")
    st.dataframe(pd.DataFrame([
        {"Measure": "10-year yield", "Baseline": f"{costco['rate']:.2%}", "Experiment": f"{exp['costco']['rate']:.2%}"},
        {"Measure": "Costco base WACC", "Baseline": f"{costco['wacc']['wacc_base']:.4%}",
         "Experiment": f"{exp['costco']['wacc']['wacc_base']:.4%}"},
        {"Measure": "Costco base value per share", "Baseline": f"${costco['value_per_share']['base']:,.2f}",
         "Experiment": f"${exp['costco']['value_per_share']['base']:,.2f}"},
        {"Measure": "Meridian Signal stress mix", "Baseline": weights_text(meridian["signal_stress"]["weights"]),
         "Experiment": weights_text(exp["meridian"]["signal_stress"]["weights"])},
        {"Measure": "Meridian base-case mix", "Baseline": weights_text(meridian["base_case"]["weights"]),
         "Experiment": weights_text(exp["meridian"]["base_case"]["weights"])},
    ]), hide_index=True)
    st.markdown("**Prediction vs actual: hit/miss table** (`records/experiment_rate_2026-11-02/score.md`)")
    score = (EXPERIMENT_DIR / "score.md").read_text(encoding="utf-8")
    st.markdown(score.split("\n", 1)[1])
    with st.expander("Locked prediction file (records/locked_changed_input_prediction.md)"):
        st.markdown((RECORDS / "locked_changed_input_prediction.md").read_text(encoding="utf-8"))

with fcff_tab:
    rec = reconciliation()
    st.subheader("FCFF gap: FY2026 actual vs FY2027 forecast")
    st.info(f"AI mode: {rec['ai_mode']}. A live model call is available only from the command line: "
            "`python system.py --live-ai` (needs GENAI_API_KEY).")
    a, b, c = st.columns(3)
    a.metric("FY2026 actual FCFF ($M)", f"{rec['fy2026_actual_fcff']:,.2f}")
    b.metric("FY2027 forecast FCFF ($M)", f"{rec['fy2027_forecast_fcff']:,.2f}")
    c.metric("Gap ($M)", f"{rec['gap']:,.2f}")

    adjusted = {a["category"]: a for a in rec["adjustments_applied"]}
    st.markdown("**Verified items — guard re-run: PASSED**")
    st.caption(f"{rec['guard_rerun']}. Saved guard file, for reference only: `{rec['source_guard_file']}`.")
    st.table(pd.DataFrame([
        {"Category": i["category"], "Direction": i["direction"], "AI amount ($M)": money(i["amount_usd_millions"]),
         "Used amount ($M)": money(adjusted[i["category"]]["adjusted_amount"] if i["category"] in adjusted
                                   else i["amount_usd_millions"]), "Page": i["page"], "Verbatim quote": i["quote"]}
        for i in rec["verified_items"]]), hide_index=True)

    for adj in rec["adjustments_applied"]:
        st.markdown(f"**Analyst adjustment, {adj['category']} item** ({adj['reviewer']}, {adj['date']}; "
                    f"method `{adj['method']}`): AI amount **{adj['original_ai_amount']:,.2f}** → adjusted "
                    f"**{adj['adjusted_amount']:,.2f}**")
        st.markdown("> " + adj["reason"].replace("\n", "\n>\n> "))

    after = rec["adjusted"] or {"by_category": rec["by_category"], "explained_net": rec["explained_net"],
                                "unexplained": rec["unexplained"]}
    categories = sorted(set(rec["by_category"]) | set(after["by_category"]))
    rows = [{"Category": c, "Net before adjustment ($M)": money(rec["by_category"].get(c, {}).get("net", 0.0)),
             "Net after adjustment ($M)": money(after["by_category"].get(c, {}).get("net", 0.0))} for c in categories]
    rows += [{"Category": "Verified items, net", "Net before adjustment ($M)": money(rec["explained_net"]),
              "Net after adjustment ($M)": money(after["explained_net"])},
             {"Category": "Not accounted for", "Net before adjustment ($M)": money(rec["unexplained"]),
              "Net after adjustment ($M)": money(after["unexplained"])}]
    st.markdown("**Totals computed by code**")
    st.dataframe(pd.DataFrame(rows), hide_index=True)
    st.warning(rec["status"].split(" Analyst adjustment")[0] +
               (f" After adjustment: {after['unexplained']:,.2f} not accounted for." if rec["adjusted"] else "") +
               " Candidate amounts may overlap and need analyst review; the gap is not resolved.")
