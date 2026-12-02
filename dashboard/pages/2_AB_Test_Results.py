import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import pandas as pd
import streamlit as st
from dashboard.components.data import choose_dataset
from dashboard.components.metrics_cards import metric_row
from src.statistics.hypothesis_testing import ab_summary
from src.statistics.power_analysis import sample_size_per_group, min_detectable_effect
from src.statistics.multiple_testing import adjust_pvalues

st.title("A/B test results")
df, truth, label = choose_dataset()
r = ab_summary(df)

metric_row({
    "Control rate": f"{r['rate_control']:.2%}",
    "Treated rate": f"{r['rate_treated']:.2%}",
    "Absolute lift": f"{r['abs_lift']:.2%}",
    "Relative lift": f"{r['rel_lift']:.1%}",
})
metric_row({
    "p-value": f"{r['p_value']:.2g}",
    "95% CI low": f"{r['ci_low']:.4f}",
    "95% CI high": f"{r['ci_high']:.4f}",
    "Cohen's h": f"{r['cohens_h']:.3f}",
})
if r["srm"]["srm_detected"]:
    st.warning("The group split is far from 50/50. See the overview page for the SRM check.")

if truth is not None:
    st.info(f"True effect: {truth:.4f}  |  Naive estimate: {r['abs_lift']:.4f}. "
            "Raise the confounding slider and watch this naive estimate drift away from the truth.")

st.subheader("Power and sample size")
c1, c2 = st.columns(2)
base = c1.number_input("Baseline conversion rate", 0.001, 0.9, 0.10, 0.01, format="%.3f")
mde = c2.number_input("Minimum lift to detect (absolute)", 0.001, 0.5, 0.02, 0.005, format="%.3f")
st.write(f"Users needed per group: **{sample_size_per_group(base, mde):,}**")

st.subheader("Multiple testing (A/B/n)")
st.caption("Enter the p-values from several variants compared with the same control, separated by commas.")
raw = st.text_input("p-values", "0.01, 0.04, 0.03, 0.20")
method = st.selectbox("Correction", ["holm", "bonferroni", "fdr_bh"])
try:
    pvals = [float(x) for x in raw.split(",") if x.strip()]
    reject, adj = adjust_pvalues(pvals, method=method)
    st.dataframe(pd.DataFrame({"raw p": pvals, "adjusted p": adj.round(4), "significant": reject}))
except ValueError:
    st.error("Enter numbers separated by commas.")
