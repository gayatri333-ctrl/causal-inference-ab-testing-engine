from statsmodels.stats.multitest import multipletests


def adjust_pvalues(pvals, method: str = "holm", alpha: float = 0.05):
    """
    Correct p-values for A/B/n tests with several variants vs control.
    method: 'bonferroni', 'holm', or 'fdr_bh' (Benjamini-Hochberg).
    Returns (reject_flags, adjusted_pvalues).
    """
    reject, adj, _, _ = multipletests(pvals, alpha=alpha, method=method)
    return reject, adj
