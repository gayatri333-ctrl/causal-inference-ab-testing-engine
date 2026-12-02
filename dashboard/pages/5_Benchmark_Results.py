import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

import pandas as pd
import streamlit as st
from dashboard.components.charts import metric_lines
from dashboard.components.metrics_cards import metric_row
from src.evaluation.metrics import bias_reduction

st.title("Benchmark results")
st.write("Each method was run on many freshly simulated datasets at every confounding level, "
         "and its estimates were compared with the known true effect.")

path = ROOT / "reports" / "benchmark_summary.csv"
if not path.exists():
    st.error("reports/benchmark_summary.csv not found. Run: python -m src.evaluation.benchmark --sims 500")
    st.stop()

summary = pd.read_csv(path)
reduction = bias_reduction(summary)

metric_row({
    "PSM bias reduction (avg)": f"{reduction['psm_reduction'].mean():.1%}",
    "IPW bias reduction (avg)": f"{reduction['ipw_reduction'].mean():.1%}",
})
st.caption("Bias reduction = 1 - |bias of adjusted method| / |bias of naive|, averaged over confounding levels above 0.")

left, right = st.columns(2)
left.plotly_chart(metric_lines(summary, "bias", "Bias vs confounding strength"), use_container_width=True)
right.plotly_chart(metric_lines(summary, "rmse", "RMSE vs confounding strength"), use_container_width=True)

st.subheader("Bias reduction by confounding level")
st.dataframe(reduction.style.format("{:.1%}"))
st.subheader("Full summary")
st.dataframe(summary.style.format({"bias": "{:.4f}", "rmse": "{:.4f}", "sd": "{:.4f}"}))
st.info("On a truly randomized experiment (confounding 0), PSM is noisier than the naive estimate, "
        "so use it only when assignment was not random.")
