import plotly.io as pio
import streamlit as st

PALETTE = ["#4F46E5", "#10B981", "#F59E0B", "#EF4444", "#06B6D4"]

CSS = """
<style>
.block-container {padding-top: 2rem; max-width: 1200px;}
[data-testid="stMetric"] {background:#F5F7FB; border:1px solid #E5E7EB; border-radius:12px; padding:14px 18px;}
[data-testid="stMetricLabel"] p {color:#6B7280; font-size:0.85rem;}
[data-testid="stMetricValue"] {font-size:1.7rem; font-weight:700;}
h1 {font-weight:800; letter-spacing:-0.02em;}
.hero {background:linear-gradient(135deg,#4F46E5 0%,#7C3AED 100%); padding:2.2rem 2.4rem; border-radius:16px; margin-bottom:1.5rem;}
.hero h1 {color:#FFFFFF; margin:0 0 .5rem 0;}
.hero p {color:#E0E7FF; font-size:1.05rem; margin:0; max-width:780px; line-height:1.6;}
.card {border:1px solid #E5E7EB; border-radius:12px; padding:1.1rem 1.3rem; background:#FFFFFF; height:100%;}
.card h4 {margin:0 0 .4rem 0; color:#1F2937;}
.card p {color:#4B5563; margin:0; font-size:.93rem; line-height:1.55;}
.footer {color:#6B7280; font-size:.85rem; margin-top:2rem;}
</style>
"""


def apply_style():
    """Shared CSS and a consistent Plotly look for every page."""
    pio.templates["plotly_white"].layout.colorway = PALETTE
    pio.templates.default = "plotly_white"
    st.markdown(CSS, unsafe_allow_html=True)