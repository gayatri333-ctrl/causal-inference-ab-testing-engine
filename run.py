import argparse
from pathlib import Path

import pandas as pd
from sqlalchemy import text

from src.database.connection import get_engine
from src.database import queries
from src.simulation.simulator import simulate_experiment, naive_estimate
from src.causal_inference.treatment_effect import att_psm, att_ipw

LEVELS = [0.0, 1.0, 2.0]


def init_db():
    """Create all tables. Warning: drops existing ones."""
    sql = Path("sql/schema.sql").read_text(encoding="utf-8-sig")
    with get_engine().begin() as conn:
        conn.execute(text(sql))
    print("Schema created.")


def load_data(n_users=20_000):
    """Simulate experiments, store users and every method's estimate, and load the benchmark summary."""
    engine = get_engine()
    for conf in LEVELS:
        df, truth = simulate_experiment(n=n_users, confounding=conf, seed=7)
        estimates = {"naive": naive_estimate(df), "psm": att_psm(df), "ipw": att_ipw(df)}
        with engine.begin() as conn:
            exp_id = conn.execute(
                text("INSERT INTO experiments (name, n_users, true_effect, confounding) "
                     "VALUES (:name, :n, :te, :c) RETURNING experiment_id"),
                {"name": f"simulated_conf_{conf}", "n": n_users, "te": float(truth), "c": conf},
            ).scalar()
            rows = df[["user_id", "age", "tenure", "past_spend", "mobile", "treated", "converted"]].copy()
            rows.insert(0, "experiment_id", exp_id)
            rows.to_sql("assignments_outcomes", conn, if_exists="append", index=False,
                        method="multi", chunksize=5000)
            for method, est in estimates.items():
                conn.execute(
                    text("INSERT INTO analysis_results (experiment_id, method, estimate) "
                         "VALUES (:e, :m, :v)"),
                    {"e": exp_id, "m": method, "v": float(est)},
                )
        print(f"Loaded experiment {exp_id} (confounding {conf}).")

    summary = pd.read_csv("reports/benchmark_summary.csv")
    with engine.begin() as conn:
        conn.execute(text("DELETE FROM benchmark_results"))
        summary.to_sql("benchmark_results", conn, if_exists="append", index=False)
    print("Loaded benchmark summary.")


def report():
    est = queries.read_sql(queries.ESTIMATES_BY_EXPERIMENT)
    table = est.pivot(index=["confounding", "true_effect"], columns="method", values="estimate")
    print("\nEstimates stored in PostgreSQL:")
    print(table.round(4))
    print("\nBenchmark rows:", len(queries.read_sql(queries.BENCHMARK_SUMMARY)))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("command", choices=["init", "load", "report"])
    args = parser.parse_args()
    {"init": init_db, "load": load_data, "report": report}[args.command]()


