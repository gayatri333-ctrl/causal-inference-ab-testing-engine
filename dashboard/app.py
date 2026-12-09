import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import pandas as pd
import streamlit as st

from dashboard.components.charts import metric_lines
from dashboard.components.style import apply_style
from src.evaluation.metrics import bias_reduction

st.set_page_config(page_title="Causal Inference Engine", page_icon="📊", layout="wide")
apply_style()


def home():
    st.markdown(
        """
        <div class="hero">
          <h1>Causal Inference &amp; A/B Testing Engine</h1>
          <p>Did the feature actually cause more conversions? A plain A/B comparison is only trustworthy when
          users are randomly assigned. This engine simulates experiments with a known true effect, then scores
          naive comparison, Propensity Score Matching, IPW and Synthetic Control against the truth.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    path = ROOT / "reports" / "benchmark_summary.csv"
    if path.exists():
        summary = pd.read_csv(path)
        red = bias_reduction(summary)
        naive_max = summary[summary["method"] == "naive"]["bias"].abs().max()

        c1, c2, c3, c4 = st.columns(4)
        c1.metric("PSM bias reduction", f"{red['psm_reduction'].mean():.1%}", help="Average over confounding levels above 0")
        c2.metric("IPW bias reduction", f"{red['ipw_reduction'].mean():.1%}", help="Average over confounding levels above 0")
        c3.metric("Worst naive bias", f"{naive_max:.3f}", help="True effect is 0.030")
        c4.metric("Confounding levels", f"{summary['confounding'].nunique()}")

        st.plotly_chart(metric_lines(summary, "bias", "Bias vs confounding strength (closer to 0 is better)"),
                        use_container_width=True)

    st.subheader("How it works")
    a, b, c = st.columns(3)
    a.markdown('<div class="card"><h4>1. Simulate</h4><p>Synthetic users with a planted true effect and a '
               'confounding dial, so every method can be scored against the real answer.</p></div>', unsafe_allow_html=True)
    b.markdown('<div class="card"><h4>2. Adjust</h4><p>Propensity Score Matching and IPW for user-level data; '
               'Synthetic Control with placebo tests for one-region launches.</p></div>', unsafe_allow_html=True)
    c.markdown('<div class="card"><h4>3. Score</h4><p>A Monte Carlo benchmark measures bias, RMSE and '
               'bias reduction over many simulated experiments.</p></div>', unsafe_allow_html=True)

    st.markdown(
        '<div class="footer">Limitation: all confounders are observed in the simulation, which is the best case for '
        'PSM and IPW. Unmeasured confounding would bring the bias back. '
        '<a href="https://github.com/gayatri333-ctrl/causal-inference-ab-testing-engine">Source code on GitHub</a></div>',
        unsafe_allow_html=True,
    )


navigation = st.navigation({
    "Overview": [
        st.Page(home, title="Home", icon=":material/home:", default=True),
    ],
    "Experiments": [
        st.Page("pages/1_Experiment_Overview.py", title="Experiment overview", icon=":material/dashboard:"),
        st.Page("pages/2_AB_Test_Results.py", title="A/B test results", icon=":material/science:"),
    ],
    "Causal methods": [
        st.Page("pages/3_Causal_Analysis.py", title="Causal analysis", icon=":material/account_tree:"),
        st.Page("pages/4_Balance_Diagnostics.py", title="Balance diagnostics", icon=":material/balance:"),
    ],
    "Evaluation": [
        st.Page("pages/5_Benchmark_Results.py", title="Benchmark results", icon=":material/leaderboard:"),
    ],
})
navigation.run()