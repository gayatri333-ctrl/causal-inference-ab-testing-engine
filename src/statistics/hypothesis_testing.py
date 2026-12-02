import pandas as pd
from scipy import stats
from statsmodels.stats.proportion import proportions_ztest

from .confidence_intervals import diff_prop_ci
from .effect_size import cohens_h, relative_lift
from src.experiments.randomization_check import srm_check


def chi_square_test(df: pd.DataFrame, group="treated", outcome="converted") -> float:
    table = pd.crosstab(df[group], df[outcome])
    return float(stats.chi2_contingency(table)[1])


def welch_t_test(df: pd.DataFrame, group="treated", outcome="converted") -> float:
    a = df.loc[df[group] == 1, outcome]
    b = df.loc[df[group] == 0, outcome]
    return float(stats.ttest_ind(a, b, equal_var=False)[1])


def ab_summary(df: pd.DataFrame, group="treated", outcome="converted") -> dict:
    """One call: lift, p-value, CI, effect size and SRM verdict for a two-group test."""
    t = df.loc[df[group] == 1, outcome]
    c = df.loc[df[group] == 0, outcome]
    x1, n1, x2, n2 = int(t.sum()), len(t), int(c.sum()), len(c)
    _, p = proportions_ztest([x1, x2], [n1, n2])
    lo, hi = diff_prop_ci(x1, n1, x2, n2)
    return {
        "rate_control": x2 / n2,
        "rate_treated": x1 / n1,
        "abs_lift": x1 / n1 - x2 / n2,
        "rel_lift": relative_lift(x1 / n1, x2 / n2),
        "p_value": float(p),
        "ci_low": lo,
        "ci_high": hi,
        "cohens_h": cohens_h(x1 / n1, x2 / n2),
        "srm": srm_check([n2, n1]),
    }
