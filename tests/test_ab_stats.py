from src.simulation.simulator import simulate_experiment
from src.statistics.hypothesis_testing import ab_summary
from src.statistics.power_analysis import sample_size_per_group
from src.statistics.multiple_testing import adjust_pvalues
from src.experiments.randomization_check import srm_check


def test_ab_summary_detects_real_effect():
    df, truth = simulate_experiment(n=100_000, confounding=0.0, seed=3)
    r = ab_summary(df)
    assert r["p_value"] < 0.05
    assert r["ci_low"] < truth < r["ci_high"]
    assert not r["srm"]["srm_detected"]


def test_sample_size_is_sensible():
    n = sample_size_per_group(0.10, 0.02)
    assert 3500 < n < 4200


def test_srm_flags_bad_split():
    assert not srm_check([5000, 5020])["srm_detected"]
    assert srm_check([5000, 5600])["srm_detected"]


def test_holm_is_stricter_than_raw():
    reject, adj = adjust_pvalues([0.01, 0.04, 0.03], method="holm")
    assert all(a >= p for a, p in zip(adj, [0.01, 0.04, 0.03]))
