import numpy as np
import pandas as pd

BALANCE_COVARIATES = ["age", "tenure", "past_spend", "mobile"]


def smd_table(treated: pd.DataFrame, control: pd.DataFrame, covariates=BALANCE_COVARIATES) -> pd.Series:
    """Standardized mean difference per covariate. Rule of thumb: |SMD| < 0.1 means balanced."""
    diff = treated[covariates].mean() - control[covariates].mean()
    pooled_sd = np.sqrt((treated[covariates].var() + control[covariates].var()) / 2)
    return diff / pooled_sd


def love_plot(before: pd.Series, after: pd.Series):
    """Plot |SMD| before vs after matching."""
    import matplotlib.pyplot as plt
    order = before.abs().sort_values().index
    plt.scatter(before.abs()[order], order, label="Before matching")
    plt.scatter(after.abs()[order], order, label="After matching")
    plt.axvline(0.1, linestyle="--", color="gray")
    plt.xlabel("Absolute standardized mean difference")
    plt.legend()
    plt.show()
