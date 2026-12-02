import numpy as np
import pandas as pd
import streamlit as st
from pathlib import Path

from src.simulation.simulator import simulate_experiment

ROOT = Path(__file__).resolve().parents[2]


@st.cache_data
def load_marketing():
    path = ROOT / "data" / "raw" / "marketing_AB.csv"
    if not path.exists():
        return None
    df = pd.read_csv(path)
    df["treated"] = (df["test group"] == "ad").astype(int)
    df["converted"] = df["converted"].astype(int)
    return df


@st.cache_data
def simulate(n, true_effect, confounding, seed):
    return simulate_experiment(n=n, true_effect=true_effect, confounding=confounding, seed=seed)


def choose_dataset():
    """Sidebar dataset picker. Returns (dataframe, true_effect_or_None, label)."""
    source = st.sidebar.radio("Dataset", ["Simulated experiment", "Marketing A/B (real)"])
    if source.startswith("Marketing"):
        df = load_marketing()
        if df is None:
            st.error("data/raw/marketing_AB.csv not found. Download it from Kaggle (see README).")
            st.stop()
        return df, None, source
    n = st.sidebar.slider("Users", 5_000, 100_000, 20_000, 5_000)
    effect = st.sidebar.slider("True effect (absolute lift)", 0.0, 0.10, 0.03, 0.005)
    conf = st.sidebar.slider("Confounding strength", 0.0, 2.0, 0.0, 0.25)
    seed = int(st.sidebar.number_input("Random seed", 0, 10_000, 0))
    df, truth = simulate(n, effect, conf, seed)
    return df, truth, source
