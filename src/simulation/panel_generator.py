import numpy as np
import pandas as pd


def generate_panel(n_units=21, n_weeks=60, launch_week=45, true_lift=0.02, seed=0):
    """
    Region-by-week conversion panel. Unit 0 is the treated region and gets +true_lift
    from launch_week on. Its pre-launch behaviour is a blend of donor regions, so a
    good synthetic control exists. Returns (long_df, true_lift).
    """
    rng = np.random.default_rng(seed)
    t = np.arange(n_weeks)
    season = np.sin(2 * np.pi * t / 52)
    trend = t / n_weeks

    base = rng.normal(0.10, 0.02, n_units)
    load_season = rng.normal(0.01, 0.005, n_units)
    load_trend = rng.normal(0.01, 0.005, n_units)

    w = rng.dirichlet(np.ones(n_units - 1))
    for arr in (base, load_season, load_trend):
        arr[0] = arr[1:] @ w

    noise = rng.normal(0, 0.003, (n_units, n_weeks))
    Y = base[:, None] + load_season[:, None] * season + load_trend[:, None] * trend + noise
    Y[0, launch_week:] += true_lift

    df = pd.DataFrame({
        "unit": np.repeat(np.arange(n_units), n_weeks),
        "week": np.tile(t, n_units),
        "rate": Y.ravel(),
    })
    return df, true_lift
