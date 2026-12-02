import numpy as np
from scipy import stats


def diff_prop_ci(x1, n1, x2, n2, alpha=0.05):
    """Wald confidence interval for p1 - p2 (treated minus control)."""
    p1, p2 = x1 / n1, x2 / n2
    se = np.sqrt(p1 * (1 - p1) / n1 + p2 * (1 - p2) / n2)
    z = stats.norm.ppf(1 - alpha / 2)
    diff = p1 - p2
    return float(diff - z * se), float(diff + z * se)
