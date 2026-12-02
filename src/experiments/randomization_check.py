from scipy import stats


def srm_check(counts, expected_ratios=None, threshold: float = 0.001):
    """
    Sample Ratio Mismatch: chi-square test of observed group sizes vs the planned split.
    A tiny p-value means assignment was NOT working as designed, so distrust the results.
    """
    total = sum(counts)
    ratios = expected_ratios or [1 / len(counts)] * len(counts)
    expected = [total * r for r in ratios]
    stat, p = stats.chisquare(counts, f_exp=expected)
    return {"chi2": float(stat), "p_value": float(p), "srm_detected": bool(p < threshold)}
