import math
from statsmodels.stats.power import NormalIndPower
from statsmodels.stats.proportion import proportion_effectsize


def sample_size_per_group(p_base: float, mde_abs: float, alpha=0.05, power=0.8) -> int:
    """Users needed in EACH group to detect an absolute lift of mde_abs."""
    h = proportion_effectsize(p_base + mde_abs, p_base)
    n = NormalIndPower().solve_power(effect_size=h, alpha=alpha, power=power, ratio=1.0)
    return math.ceil(n)


def min_detectable_effect(p_base: float, n_per_group: int, alpha=0.05, power=0.8) -> float:
    """Smallest absolute lift detectable with n_per_group users in each group."""
    h = NormalIndPower().solve_power(nobs1=n_per_group, alpha=alpha, power=power, ratio=1.0)
    lo, hi = 0.0, 1 - p_base - 1e-9
    for _ in range(60):
        mid = (lo + hi) / 2
        if proportion_effectsize(p_base + mid, p_base) < h:
            lo = mid
        else:
            hi = mid
    return float(hi)
