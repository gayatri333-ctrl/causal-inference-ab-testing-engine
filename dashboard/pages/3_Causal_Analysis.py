import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import pandas as pd
import streamlit as st
from dashboard.components.data import simulate
from dashboard.components.charts import estimates_bar, synthetic_chart, placebo_hist
from dashboard.components.metrics_cards import metric_row
from src.simulation.simulator import naive_estimate
from src.causal_inference.treatment_effect import att_psm, att_ipw
from src.simulation.panel_generator import generate_panel
from src.causal_inference.synthetic_control import run_synthetic_control

st.title("Causal analysis")
tab1, tab2 = st.tabs(["Propensity methods (user-level)", "Synthetic control (region-level)"])


@st.cache_data
def run_estimates(n, effect, conf, seed):
    df, truth = simulate(n, effect, conf, seed)
    return truth, {"Naive": naive_estimate(df), "PSM": att_psm(df), "IPW": att_ipw(df)}


@st.cache_data
def run_sc(lift, seed):
    panel, truth = generate_panel(true_lift=lift, seed=seed)
    return truth, run_synthetic_control(panel, treated_unit=0, launch_week=45)


with tab1:
    st.write("Users self-select into the feature, so a naive comparison is biased. "
             "Raise the confounding slider to see the naive estimate drift while PSM and IPW stay close to the truth.")
    c1, c2, c3 = st.columns(3)
    n = c1.slider("Users", 5_000, 50_000, 20_000, 5_000)
    effect = c2.slider("True effect", 0.0, 0.10, 0.03, 0.005)
    conf = c3.slider("Confounding", 0.0, 2.0, 1.5, 0.25)
    truth, est = run_estimates(n, effect, conf, 0)
    metric_row({"True effect": f"{truth:.4f}", **{k: f"{v:.4f}" for k, v in est.items()}})
    st.plotly_chart(estimates_bar(truth, est), use_container_width=True)
    st.dataframe(pd.DataFrame({
        "estimate": est,
        "error vs truth": {k: v - truth for k, v in est.items()},
    }).style.format("{:.4f}"))
    st.caption("A single run is noisy. The benchmark page averages hundreds of runs.")

with tab2:
    st.write("One region launches a feature. The synthetic control is a weighted blend of untreated regions "
             "that tracked it before launch. The gap after launch is the estimated effect.")
    c1, c2 = st.columns(2)
    lift = c1.slider("True lift after launch", 0.0, 0.05, 0.02, 0.005)
    seed = int(c2.number_input("Seed", 0, 1000, 1))
    truth, res = run_sc(lift, seed)
    metric_row({
        "True lift": f"{truth:.4f}",
        "Estimated lift": f"{res['effect']:.4f}",
        "Pre-launch fit RMSE": f"{res['pre_rmse']:.4f}",
        "Placebo p-value": f"{res['p_value']:.3f}",
    })
    left, right = st.columns(2)
    left.plotly_chart(synthetic_chart(res["actual"], res["synthetic"], 45), use_container_width=True)
    right.plotly_chart(placebo_hist(res["placebo_effects"], res["effect"]), use_container_width=True)
