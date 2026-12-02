from src.simulation.panel_generator import generate_panel
from src.causal_inference.synthetic_control import run_synthetic_control


def test_synthetic_control_recovers_lift():
    panel, truth = generate_panel(true_lift=0.02, seed=1)
    res = run_synthetic_control(panel, treated_unit=0, launch_week=45)
    assert abs(res["effect"] - truth) < 0.005
    assert res["pre_rmse"] < 0.006


def test_placebo_effects_are_smaller_than_real_effect():
    panel, _ = generate_panel(true_lift=0.02, seed=1)
    res = run_synthetic_control(panel, treated_unit=0, launch_week=45)
    assert res["p_value"] < 0.1
