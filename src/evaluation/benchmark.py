import argparse
import numpy as np
import pandas as pd
from joblib import Parallel, delayed

from src.simulation.simulator import simulate_experiment, naive_estimate
from src.causal_inference.treatment_effect import att_psm, att_ipw
from src.evaluation.metrics import summarize, bias_reduction


def _one_run(confounding, seed, n, true_effect):
    df, truth = simulate_experiment(n=n, true_effect=true_effect, confounding=confounding, seed=seed)
    return {
        "confounding": confounding, "seed": seed, "truth": truth,
        "naive": naive_estimate(df), "psm": att_psm(df), "ipw": att_ipw(df),
    }


def run_benchmark(levels=(0, 0.5, 1, 1.5, 2), n_sims=100, n=10_000, true_effect=0.03, n_jobs=-1):
    """Monte Carlo: n_sims fresh datasets per confounding level, every method on each one."""
    jobs = [(c, 10_000 * li + 10 * i) for li, c in enumerate(levels) for i in range(n_sims)]
    rows = Parallel(n_jobs=n_jobs)(delayed(_one_run)(c, s, n, true_effect) for c, s in jobs)
    return pd.DataFrame(rows)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--sims", type=int, default=100)
    parser.add_argument("--n", type=int, default=10_000)
    parser.add_argument("--jobs", type=int, default=-1)
    args = parser.parse_args()

    results = run_benchmark(n_sims=args.sims, n=args.n, n_jobs=args.jobs)
    summary = summarize(results)
    reduction = bias_reduction(summary)

    results.to_csv("data/processed/benchmark_results.csv", index=False)
    summary.to_csv("reports/benchmark_summary.csv", index=False)

    pd.set_option("display.float_format", lambda v: f"{v:.4f}")
    print(summary.to_string(index=False))
    print("\nBias reduction vs naive, by confounding level:")
    print(reduction)
    print("\nAverage over confounding levels > 0:")
    print(reduction.mean())
