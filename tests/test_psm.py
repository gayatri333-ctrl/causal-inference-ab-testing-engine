from src.simulation.simulator import simulate_experiment, naive_estimate
from src.causal_inference.propensity_score import add_propensity
from src.causal_inference.matching import match_att
from src.causal_inference.treatment_effect import att_psm
from src.causal_inference.balance import smd_table


def test_psm_beats_naive_under_confounding():
    df, truth = simulate_experiment(n=50_000, confounding=2.0, seed=42)
    naive_err = abs(naive_estimate(df) - truth)
    psm_err = abs(att_psm(df) - truth)
    assert psm_err < 0.5 * naive_err


def test_matching_improves_balance():
    df, _ = simulate_experiment(n=50_000, confounding=2.0, seed=42)
    d = add_propensity(df)
    t, c = match_att(d)
    before = smd_table(d[d["treated"] == 1], d[d["treated"] == 0]).abs().max()
    after = smd_table(t, c).abs().max()
    assert after < before
