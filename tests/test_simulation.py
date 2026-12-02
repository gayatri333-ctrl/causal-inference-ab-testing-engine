from src.simulation.simulator import simulate_experiment, naive_estimate


def test_randomized_naive_is_close_to_truth():
    df, truth = simulate_experiment(n=100_000, confounding=0.0, seed=42)
    assert abs(naive_estimate(df) - truth) < 0.01


def test_confounding_biases_naive_estimate():
    df, truth = simulate_experiment(n=100_000, confounding=2.0, seed=42)
    assert naive_estimate(df) - truth > 0.01