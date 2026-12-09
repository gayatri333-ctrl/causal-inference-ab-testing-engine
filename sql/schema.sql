DROP TABLE IF EXISTS analysis_results, assignments_outcomes, experiments, benchmark_results CASCADE;

CREATE TABLE experiments (
    experiment_id SERIAL PRIMARY KEY,
    name          TEXT NOT NULL,
    n_users       INTEGER NOT NULL,
    true_effect   DOUBLE PRECISION NOT NULL,
    confounding   DOUBLE PRECISION NOT NULL,
    created_at    TIMESTAMP DEFAULT NOW()
);

CREATE TABLE assignments_outcomes (
    experiment_id INTEGER NOT NULL REFERENCES experiments(experiment_id),
    user_id       INTEGER NOT NULL,
    age           DOUBLE PRECISION,
    tenure        DOUBLE PRECISION,
    past_spend    DOUBLE PRECISION,
    mobile        INTEGER,
    treated       INTEGER NOT NULL,
    converted     INTEGER NOT NULL,
    PRIMARY KEY (experiment_id, user_id)
);

CREATE INDEX idx_ao_treated ON assignments_outcomes (experiment_id, treated);

CREATE TABLE analysis_results (
    result_id     SERIAL PRIMARY KEY,
    experiment_id INTEGER NOT NULL REFERENCES experiments(experiment_id),
    method        TEXT NOT NULL,
    estimate      DOUBLE PRECISION NOT NULL,
    created_at    TIMESTAMP DEFAULT NOW()
);

CREATE TABLE benchmark_results (
    confounding DOUBLE PRECISION NOT NULL,
    method      TEXT NOT NULL,
    bias        DOUBLE PRECISION,
    rmse        DOUBLE PRECISION,
    sd          DOUBLE PRECISION
);
