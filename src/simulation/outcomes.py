import numpy as np
import pandas as pd
from .user_generator import standardize


def generate_outcomes(df: pd.DataFrame, true_effect: float = 0.03, seed: int = 2) -> pd.DataFrame:
    """
    Baseline conversion depends on the SAME covariates that drive treatment.
    That shared dependence is what creates confounding bias.
    """
    rng = np.random.default_rng(seed)
    z = standardize(df)
    logit_y = -2.5 + 0.7 * z["tenure"] + 0.5 * z["past_spend"] + 0.3 * df["mobile"]
    p0 = 1 / (1 + np.exp(-logit_y))
    p1 = np.clip(p0 + true_effect, 0, 1)

    out = df.copy()
    out["p0"], out["p1"] = p0, p1
    out["converted"] = rng.binomial(1, np.where(out["treated"] == 1, p1, p0))
    return out
