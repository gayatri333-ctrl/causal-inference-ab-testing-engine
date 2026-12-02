import numpy as np
import pandas as pd
from .user_generator import standardize


def assign_treatment(df: pd.DataFrame, confounding: float = 0.0, seed: int = 1) -> pd.DataFrame:
    """
    confounding = 0  -> pure randomization (a true A/B test)
    confounding > 0  -> long-tenured, high-spend users are more likely to get the feature
    """
    rng = np.random.default_rng(seed)
    z = standardize(df)
    logit = confounding * (0.8 * z["tenure"] + 0.6 * z["past_spend"])
    p_treat = 1 / (1 + np.exp(-logit))
    out = df.copy()
    out["treated"] = rng.binomial(1, p_treat)
    return out
