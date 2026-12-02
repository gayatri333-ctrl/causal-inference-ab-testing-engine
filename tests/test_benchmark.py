from src.evaluation.benchmark import run_benchmark
from src.evaluation.metrics import summarize, bias_reduction


def test_benchmark_runs_and_shapes_are_right():
    res = run_benchmark(levels=(0, 2), n_sims=3, n=5_000, n_jobs=1)
    assert len(res) == 6
    assert {"naive", "psm", "ipw", "truth"} <= set(res.columns)
    summary = summarize(res)
    assert len(summary) == 6
    assert list(bias_reduction(summary).index) == [2]
