import numpy as np
import pandas as pd
from .propensity_score import add_propensity, trim_to_overlap
from .matching import match_att


def att_psm(df: pd.DataFrame, outcome: str = "converted", caliper_sd: float = 0.2) -> float:
    """ATT estimate from propensity score matching."""
    d = trim_to_overlap(add_propensity(df))
    t, c = match_att(d, caliper_sd)
    return t[outcome].mean() - c[outcome].mean()


def att_ipw(df: pd.DataFrame, outcome: str = "converted") -> float:
    """ATT estimate from inverse propensity weighting (controls weighted by ps / (1 - ps))."""
    d = add_propensity(df)
    t = d[d["treated"] == 1]
    c = d[d["treated"] == 0]
    w = c["ps"] / (1 - c["ps"])
    return t[outcome].mean() - np.average(c[outcome], weights=w)


def att_psm_ci(df: pd.DataFrame, n_boot: int = 100, seed: int = 0, alpha: float = 0.05):
    """Bootstrap percentile CI for the PSM estimate (refits the propensity model each time)."""
    rng = np.random.default_rng(seed)
    estimates = []
    for _ in range(n_boot):
        sample = df.sample(len(df), replace=True, random_state=int(rng.integers(10**9)))
        estimates.append(att_psm(sample))
    return tuple(np.quantile(estimates, [alpha / 2, 1 - alpha / 2]))
