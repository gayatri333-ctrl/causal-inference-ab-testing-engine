import streamlit as st

st.set_page_config(page_title="Causal Inference & A/B Testing Engine", layout="wide")

st.title("Causal Inference & A/B Testing Engine")
st.write(
    "Companies ship features and want to know whether the feature caused more conversions. "
    "A plain A/B comparison is only trustworthy when users are randomly assigned. "
    "This project shows how bias creeps in when they are not, and how Propensity Score Matching, "
    "IPW and Synthetic Control remove it. Because the data is simulated, the true effect is known, "
    "so every method can be scored against the truth."
)
st.markdown(
    "- **Experiment overview:** group sizes and the sample ratio mismatch check\n"
    "- **A/B test results:** lift, p-value, confidence interval, power and multiple-testing correction\n"
    "- **Causal analysis:** naive vs PSM vs IPW, and synthetic control\n"
    "- **Balance diagnostics:** love plot and propensity score overlap\n"
    "- **Benchmark results:** Monte Carlo comparison of bias, RMSE and bias reduction"
)
st.info("Use the pages in the left sidebar. Most pages have sliders to change the simulation.")
