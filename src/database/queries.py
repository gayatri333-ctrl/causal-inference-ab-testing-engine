import pandas as pd
from sqlalchemy import text

from .connection import get_engine

ESTIMATES_BY_EXPERIMENT = """
SELECT e.experiment_id, e.confounding, e.true_effect, a.method, a.estimate
FROM analysis_results a
JOIN experiments e USING (experiment_id)
ORDER BY e.confounding, a.method
"""

BENCHMARK_SUMMARY = "SELECT * FROM benchmark_results ORDER BY confounding, method"


def read_sql(query: str) -> pd.DataFrame:
    with get_engine().connect() as conn:
        return pd.read_sql(text(query), conn)
