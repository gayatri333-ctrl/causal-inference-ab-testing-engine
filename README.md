# Causal Inference & A/B Testing Engine

![tests](https://github.com/gayatri333-ctrl/causal-inference-ab-testing-engine/actions/workflows/tests.yml/badge.svg)

**[Live dashboard](https://causal-inference-ab-testing-engine-nyifjynz7fhbfu6ks6jvvk.streamlit.app/)**


![Dashboard home](reports/figures/home.png)

![Causal analysis: naive vs PSM vs IPW](reports/figures/causal_analysis.png)

![Benchmark results](reports/figures/benchmark.png)
An end-to-end toolkit for analysing product experiments when randomisation is imperfect or impossible.
It simulates experiments with a **known true effect**, then measures how far naive A/B comparisons,
Propensity Score Matching (PSM), Inverse Propensity Weighting (IPW) and Synthetic Control land from the truth.
A Streamlit dashboard lets you explore every method interactively.

## The problem

A plain A/B comparison is only valid when users are randomly assigned. In practice, power users opt into
beta features, launches happen in one region only, and groups end up imbalanced. The raw difference is then
biased by **confounders**: variables that affect both who got the feature and whether they convert.

## Results

https://causal-inference-ab-testing-engine-nyifjynz7fhbfu6ks6jvvk.streamlit.app/

Monte Carlo benchmark: 200 simulated experiments (10,000 users each) at each of 5 confounding levels,
1,000 runs in total, with a true effect of +3.0 percentage points. Every estimate is compared with the truth.

| Confounding | Bias: Naive | Bias: PSM | Bias: IPW | RMSE: Naive | RMSE: PSM | RMSE: IPW |
|---|---|---|---|---|---|---|
| 0.0 (randomised) | -0.0003 | -0.0001 | -0.0003 | 0.0067 | 0.0090 | 0.0066 |
| 0.5 | 0.0476 | 0.0008 | 0.0005 | 0.0481 | 0.0094 | 0.0085 |
| 1.0 | 0.0776 | 0.0020 | 0.0020 | 0.0778 | 0.0130 | 0.0148 |
| 1.5 | 0.0951 | 0.0002 | 0.0000 | 0.0953 | 0.0186 | 0.0346 |
| 2.0 | 0.1074 | 0.0004 | 0.0054 | 0.1076 | 0.0228 | 0.0511 |

- **Bias reduction versus naive** (averaged over confounding levels above 0): **PSM 98.8%**, **IPW 97.9%**.
- Under strong confounding the naive estimate overstates the lift by more than 3x.
- PSM and IPW are both essentially unbiased, but **IPW is much noisier** at high confounding (extreme weights).
- On a truly randomised experiment (confounding 0), PSM is *noisier* than the naive estimate because matching
  discards data. Use it only when assignment was not random.

![Bias and RMSE vs confounding strength](reports/figures/bias_vs_confounding.png)

Bias reduction is defined as `1 - |bias_adjusted| / |bias_naive|`.

### Real data check

On the Kaggle *Marketing A/B Testing* dataset (588k users), ad users converted at 2.55% against 1.79% for the
PSA control (+0.77 pp, 95% CI [0.60, 0.94], p < 0.001, Cohen's h = 0.05). The built-in **sample ratio mismatch**
check flags the roughly 96/4 split, so assignment would need verifying before trusting the lift in a real setting.

## What is inside

| Module | What it does |
|---|---|
| `src/simulation/` | Synthetic users with a tunable confounding strength and a planted true effect; region-by-week panel generator |
| `src/statistics/` | Two-proportion z-test, chi-square, Welch t-test, confidence intervals, power and sample size, effect size, multiple-testing correction (Bonferroni, Holm, Benjamini-Hochberg) |
| `src/experiments/` | Sample ratio mismatch check |
| `src/causal_inference/` | Propensity scores, caliper matching, IPW, standardised mean differences and love plots, synthetic control with placebo tests |
| `src/evaluation/` | Monte Carlo benchmark: bias, RMSE and bias reduction |
| `dashboard/` | Streamlit app with five pages |
| `tests/` | pytest suite for the simulator, A/B statistics, PSM, synthetic control and benchmark |

## Methods

- **PSM:** logistic propensity model, 1:1 nearest-neighbour matching on the logit of the score with replacement
  and a caliper of 0.2 standard deviations, overlap trimming, and balance checked with standardised mean differences.
- **IPW:** ATT weighting of controls by `ps / (1 - ps)`.
- **Synthetic control:** non-negative weights summing to one, fitted on the pre-launch period with `scipy.optimize`,
  plus a placebo test across donor regions.
- **Classical A/B:** z-test with Wald confidence interval, power analysis, and Holm / Bonferroni / BH corrections for A/B/n.

## Limitations

- The benchmark is simulated, and **all confounders are observed**. PSM and IPW only adjust for variables in the
  propensity model, so unmeasured confounding would bring the bias back. That is the best case for these methods.
- The propensity model has the same functional form as the simulated assignment, which makes the task easier than
  real data would.
- Synthetic control needs a good pre-launch fit and enough comparable donor regions.
- The plain bootstrap confidence interval for matching with replacement is only approximate.

## Run it

```bash
git clone https://github.com/gayatri333-ctrl/causal-inference-ab-testing-engine.git
cd causal-inference-ab-testing-engine
python -m venv venv
venv\Scripts\activate          # Mac/Linux: source venv/bin/activate
pip install -r requirements.txt
pytest                         # run the tests
python -m src.evaluation.benchmark --sims 200    # regenerate the benchmark
streamlit run dashboard/app.py                    # launch the dashboard
```

The real-data pages need `marketing_AB.csv` from the Kaggle dataset
[Marketing A/B Testing](https://www.kaggle.com/datasets/faviovaz/marketing-ab-testing) placed in `data/raw/`.

## Stack

Python, NumPy, pandas, SciPy, Statsmodels, scikit-learn, Plotly, Streamlit, pytest.
## Database (PostgreSQL)

Experiments, user-level assignments and outcomes, per-method estimates and the benchmark summary are stored in
PostgreSQL (schema in `sql/schema.sql`, loader and report in `run.py`). The deployed dashboard reads the CSV
outputs, so no database is needed to view it.

```bash
pip install -r requirements-db.txt
# 1. Have a local PostgreSQL server running and create a database called "causal"
# 2. Copy .env.example to .env and put your own password in it
python run.py init          # create tables (drops existing ones)
python run.py load          # simulate experiments and store results
python run.py report        # read the stored estimates back with a SQL join
```

The estimates printed by `report` come from a single run per confounding level and are noisy.
The Monte Carlo benchmark above is the reliable result.
