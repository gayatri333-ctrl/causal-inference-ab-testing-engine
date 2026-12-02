import numpy as np
import pandas as pd

COVARIATES = ["age", "tenure", "past_spend"]


def generate_users(n: int = 20_000, seed: int = 0) -> pd.DataFrame:
    """Create synthetic users with realistic, skewed covariates."""
    rng = np.random.default_rng(seed)
    return pd.DataFrame({
        "user_id": np.arange(n),
        "age": rng.normal(35, 10, n).clip(18, 80),
        "tenure": rng.exponential(12, n),
        "past_spend": rng.gamma(2, 50, n),
        "mobile": rng.binomial(1, 0.6, n),
    })


def standardize(df: pd.DataFrame, cols=COVARIATES) -> pd.DataFrame:
    """Z-score covariates so effect sizes are comparable."""
    return (df[cols] - df[cols].mean()) / df[cols].std()
