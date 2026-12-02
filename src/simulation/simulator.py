import pandas as pd
from .user_generator import generate_users
from .assignment import assign_treatment
from .outcomes import generate_outcomes


def simulate_experiment(n=20_000, true_effect=0.03, confounding=0.0, seed=0):
    """Returns (dataframe, true_ATT). The true ATT is the real answer methods are scored against."""
    df = generate_users(n, seed)
    df = assign_treatment(df, confounding, seed + 1)
    df = generate_outcomes(df, true_effect, seed + 2)
    true_att = (df.loc[df.treated == 1, "p1"] - df.loc[df.treated == 1, "p0"]).mean()
    return df, true_att


def naive_estimate(df: pd.DataFrame) -> float:
    """Plain difference in conversion rates, ignoring confounders."""
    return df.loc[df.treated == 1, "converted"].mean() - df.loc[df.treated == 0, "converted"].mean()
