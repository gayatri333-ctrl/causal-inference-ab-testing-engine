from statsmodels.stats.proportion import proportion_effectsize


def cohens_h(p1: float, p2: float) -> float:
    """Effect size for a difference between two proportions."""
    return float(proportion_effectsize(p1, p2))


def relative_lift(p_treat: float, p_control: float) -> float:
    """(treated - control) / control."""
    return float((p_treat - p_control) / p_control)
