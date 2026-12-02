import numpy as np
import pandas as pd
import statsmodels.api as sm

COVARIATES = ["age", "tenure", "past_spend", "mobile"]


def fit_propensity(df: pd.DataFrame, covariates=COVARIATES, treatment="treated"):
    """Logistic regression: P(treated | covariates)."""
    X = sm.add_constant(df[covariates])
    model = sm.Logit(df[treatment], X).fit(disp=0)
    ps = model.predict(X).clip(1e-6, 1 - 1e-6)
    return ps, model


def add_propensity(df: pd.DataFrame, covariates=COVARIATES) -> pd.DataFrame:
    """Return a copy of df with 'ps' and 'logit_ps' columns."""
    ps, _ = fit_propensity(df, covariates)
    out = df.copy()
    out["ps"] = ps
    out["logit_ps"] = np.log(ps / (1 - ps))
    return out


def trim_to_overlap(df: pd.DataFrame) -> pd.DataFrame:
    """Keep only units inside the common-support region of the propensity score."""
    t = df.loc[df["treated"] == 1, "ps"]
    c = df.loc[df["treated"] == 0, "ps"]
    lo, hi = max(t.min(), c.min()), min(t.max(), c.max())
    return df[(df["ps"] >= lo) & (df["ps"] <= hi)]
