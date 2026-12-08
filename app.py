"""Capstone committee system — skeleton. Run: python -m streamlit run app.py"""

import streamlit as st

from shared_rate import VINTAGES, shared_rate

st.set_page_config(page_title="Capstone Committee System", layout="wide")
st.title("Capstone committee system")
st.caption("Education, not investment advice. Skeleton: only the shared rate is wired.")

with st.sidebar:
    vintage = st.selectbox("DGS10 ALFRED vintage", tuple(VINTAGES))
    decision_date = st.text_input("Decision date (YYYY-MM-DD)", vintage)

rate_tab, valuation_tab, mandate_tab, decision_tab = st.tabs(
    ["Shared rate", "Valuation (Costco)", "Mandate (Meridian)", "Decision"])

with rate_tab:
    try:
        r = shared_rate(decision_date, vintage)
    except ValueError as err:
        st.error(str(err))
    else:
        a, b, c = st.columns(3)
        a.metric("10-year yield", f"{r['yield_pct']:.2f}%")
        b.metric("Observation date", r["observation_date"])
        c.metric("Vintage", r["vintage"])
        st.write("This one rate feeds Costco's cost of equity and Meridian's 10-year sleeve. "
                 "Project 1 used 5.09% (2026-10-16); Project 2's signal used 4.98% (2026-10-29). Same series, different dates.")

for tab in (valuation_tab, mandate_tab, decision_tab):
    with tab:
        st.info("Not built yet. Waiting on the design decision and the committed prediction file.")
