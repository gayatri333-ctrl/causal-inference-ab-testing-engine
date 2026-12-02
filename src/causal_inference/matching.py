import pandas as pd
from sklearn.neighbors import NearestNeighbors


def match_att(df: pd.DataFrame, caliper_sd: float = 0.2, treatment: str = "treated"):
    """
    1:1 nearest-neighbour matching on the logit of the propensity score,
    with replacement and a caliper (0.2 x SD of the logit, a standard rule).
    Treated users with no control within the caliper are dropped.
    Returns (matched_treated, matched_control), row-aligned.
    """
    treated = df[df[treatment] == 1]
    control = df[df[treatment] == 0]
    caliper = caliper_sd * df["logit_ps"].std()

    nn = NearestNeighbors(n_neighbors=1).fit(control[["logit_ps"]])
    dist, idx = nn.kneighbors(treated[["logit_ps"]])
    keep = dist[:, 0] <= caliper

    matched_treated = treated[keep]
    matched_control = control.iloc[idx[keep, 0]]
    return matched_treated, matched_control
