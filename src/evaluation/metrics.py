import numpy as np
import pandas as pd


def summarize(results: pd.DataFrame) -> pd.DataFrame:
    """Bias, RMSE and spread of each method's estimates, per confounding level."""
    long = results.melt(
        id_vars=["confounding", "seed", "truth"],
        value_vars=["naive", "psm", "ipw"],
        var_name="method", value_name="estimate",
    )
    long["error"] = long["estimate"] - long["truth"]
    return (
        long.groupby(["confounding", "method"])
        .agg(
            bias=("error", "mean"),
            rmse=("error", lambda e: float(np.sqrt((e ** 2).mean()))),
            sd=("estimate", "std"),
        )
        .reset_index()
    )


def bias_reduction(summary: pd.DataFrame) -> pd.DataFrame:
    """1 - |bias_adjusted| / |bias_naive|. Level 0 is excluded because naive has no bias to remove."""
    piv = summary.pivot(index="confounding", columns="method", values="bias").abs()
    out = pd.DataFrame({
        "psm_reduction": 1 - piv["psm"] / piv["naive"],
        "ipw_reduction": 1 - piv["ipw"] / piv["naive"],
    })
    return out.loc[out.index > 0]
