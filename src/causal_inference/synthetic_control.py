import numpy as np
import pandas as pd
from scipy.optimize import minimize


def fit_weights(y_pre, X_pre):
    """Non-negative weights summing to 1 that best reproduce the treated unit pre-launch."""
    J = X_pre.shape[1]
    res = minimize(
        lambda w: np.sum((y_pre - X_pre @ w) ** 2),
        x0=np.ones(J) / J,
        method="SLSQP",
        bounds=[(0, 1)] * J,
        constraints=[{"type": "eq", "fun": lambda w: w.sum() - 1}],
    )
    return res.x


def _gap(wide, treated, donors, launch_week):
    pre, post = wide.index < launch_week, wide.index >= launch_week
    w = fit_weights(wide.loc[pre, treated].values, wide.loc[pre, donors].values)
    synth = wide[donors].values @ w
    gap = wide[treated].values - synth
    return w, synth, gap, pre, post


def run_synthetic_control(panel: pd.DataFrame, treated_unit: int, launch_week: int):
    """Synthetic control estimate plus a placebo test (each donor pretends to be treated)."""
    wide = panel.pivot(index="week", columns="unit", values="rate")
    donors = [u for u in wide.columns if u != treated_unit]

    w, synth, gap, pre, post = _gap(wide, treated_unit, donors, launch_week)
    effect = float(gap[post].mean())
    pre_rmse = float(np.sqrt((gap[pre] ** 2).mean()))

    placebo = []
    for d in donors:
        others = [u for u in donors if u != d]
        _, _, g, _, _ = _gap(wide, d, others, launch_week)
        placebo.append(float(g[post].mean()))

    p_value = (np.sum(np.abs(placebo) >= abs(effect)) + 1) / (len(placebo) + 1)
    return {
        "effect": effect,
        "pre_rmse": pre_rmse,
        "weights": dict(zip(donors, np.round(w, 3))),
        "synthetic": pd.Series(synth, index=wide.index),
        "actual": wide[treated_unit],
        "placebo_effects": placebo,
        "p_value": float(p_value),
    }
