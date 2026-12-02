import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import pandas as pd
import streamlit as st
from dashboard.components.data import simulate
from dashboard.components.charts import love_chart, overlap_hist
from src.causal_inference.propensity_score import add_propensity
from src.causal_inference.matching import match_att
from src.causal_inference.balance import smd_table

st.title("Balance diagnostics")
st.write("Matching only works if it makes the treated and control groups look alike. "
         "A standardized mean difference (SMD) below 0.1 is the usual rule of thumb for balance.")

c1, c2 = st.columns(2)
n = c1.slider("Users", 5_000, 50_000, 20_000, 5_000)
conf = c2.slider("Confounding", 0.0, 2.0, 1.5, 0.25)


@st.cache_data
def run_balance(n, conf):
    df, _ = simulate(n, 0.03, conf, 0)
    d = add_propensity(df)
    t, c = match_att(d)
    before = smd_table(d[d["treated"] == 1], d[d["treated"] == 0])
    after = smd_table(t, c)
    return d, before, after, len(t), int(d["treated"].sum())


d, before, after, n_matched, n_treated = run_balance(n, conf)
st.write(f"Matched {n_matched:,} of {n_treated:,} treated users within the caliper.")

left, right = st.columns(2)
left.subheader("Love plot")
left.plotly_chart(love_chart(before, after), use_container_width=True)
right.subheader("Propensity score overlap")
right.plotly_chart(overlap_hist(d), use_container_width=True)

st.subheader("SMD table")
st.dataframe(pd.DataFrame({"before matching": before, "after matching": after}).style.format("{:.3f}"))
