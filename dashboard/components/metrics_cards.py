import streamlit as st


def metric_row(items: dict):
    """Show a row of metric cards from {label: value}."""
    cols = st.columns(len(items))
    for col, (label, value) in zip(cols, items.items()):
        col.metric(label, value)
