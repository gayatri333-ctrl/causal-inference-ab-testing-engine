import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import streamlit as st
from dashboard.components.data import choose_dataset
from dashboard.components.metrics_cards import metric_row
from src.experiments.randomization_check import srm_check

st.title("Experiment overview")
df, truth, label = choose_dataset()

n_t = int(df["treated"].sum())
n_c = len(df) - n_t
metric_row({
    "Users": f"{len(df):,}",
    "Treated": f"{n_t:,}",
    "Control": f"{n_c:,}",
    "Treated share": f"{n_t / len(df):.1%}",
})

st.subheader("Sample ratio mismatch (SRM) check")
planned = st.slider("Planned share of users in the treated group", 0.01, 0.99, 0.50, 0.01)
srm = srm_check([n_c, n_t], [1 - planned, planned])
if srm["srm_detected"]:
    st.error(f"SRM detected (p = {srm['p_value']:.2g}). Group sizes differ from the plan, "
             "so verify the assignment process before trusting the results.")
else:
    st.success(f"No SRM detected (p = {srm['p_value']:.2g}). Group sizes match the plan.")

st.subheader("Conversion by group")
table = df.groupby("treated")["converted"].agg(users="count", conversions="sum", rate="mean")
table.index = table.index.map({0: "Control", 1: "Treated"})
st.dataframe(table.style.format({"rate": "{:.2%}"}))

if truth is not None:
    st.info(f"True effect planted in this simulation: {truth:.4f}")
