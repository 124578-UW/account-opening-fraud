# Account-opening fraud detection

A fraud model for bank account applications, evaluated the way a fraud team would evaluate it: how much fraud it catches within a fixed budget of customer friction, whether it holds up on future months, whether it treats age groups fairly, and whether each flag can be explained.

## Results (held-out test months, never used for any decision)

| | |
|---|---|
| **Fraud caught** | **55.8%** (1,606 of 2,878 fraudulent applications) |
| **Genuine applicants sent for an extra check** | **5.3%** (cut-off fixed in advance on the validation month) |
| Ranking quality (PR-AUC) | 0.193, against a 0.014 baseline |
| Model | Gradient boosting (LightGBM), bank-traffic columns removed |

![Fraud caught by month](reports/figures/fraud_caught_by_month.png)

The model scores about 74% on the months it learned from and 52 to 57% on months it never saw. Reporting the in-sample number would have overstated performance by almost 20 points.

## Key findings

1. **Accuracy is meaningless here.** Fraud is 1.1% of applications, so a model that approves everyone is 98.9% accurate and catches nothing. All models are compared on **fraud caught at a 5% false-positive rate** (the dataset's benchmark metric) and PR-AUC.
2. **Missing information is a strong signal.** Applicants with no previous address on file are 4.7x more likely to be fraudulent; an unknown planned deposit, 2.5x. Missing values are encoded as their own yes/no features instead of being filled in.
3. **Fraudsters pick identities that qualify for large limits.** A requested credit limit above 1,500 combined with a top income bracket has a 15% fraud rate on training data and 15.9% on the validation month (13x average). This combined feature improves ranking quality (PR-AUC 0.157 to 0.166).
4. **A simple model is nearly as good.** Logistic regression catches 51.7% vs 53.4% for gradient boosting on validation, a useful fallback where explainability matters most. L1 regularization removes 17 of 57 features with no loss.
5. **Bank-traffic features drift and add nothing.** The `velocity_*` columns describe overall application volume, not the applicant, shift heavily over time (PSI up to 3.7), and every model did as well or better without them.
6. **The default 0.5 threshold catches 2.5% of fraud.** The cut-off is a business choice: a 5% friction budget was chosen over the cost-minimizing cut-off, which saves about 6% more but sends twice as many genuine customers for a check.

![What the model relies on](reports/figures/top_signals.png)

## Fairness: an open issue

At the chosen cut-off, genuine applicants aged 50 and over are sent for an extra check **3.1x as often** as younger applicants (11.4% vs 3.7% on validation; 12.7% vs 3.9% on test). Removing age as a feature reduces the gap to 2.2x for a 0.5-point loss in fraud caught; the remaining gap comes from features that act as proxies for age. This model is not fit for use without a fair-lending review and a mitigation decision. Details in [the model card](reports/model_card.md).

![Fairness by age](reports/figures/fairness_by_age.png)

## Approach

| Step | Notebook |
|---|---|
| Why accuracy fails, and the six questions a fraud model must answer | [`00_why_these_six_questions`](notebooks/00_why_these_six_questions.ipynb) |
| Exploration: missing values, single-feature signal, leakage, drift | [`01_eda`](notebooks/01_eda.ipynb) |
| Features and model comparison (logistic regression, L1, decision tree, gradient boosting) | [`02_models`](notebooks/02_models.ipynb) |
| Cut-off, SHAP reason codes, fairness, final test | [`03_final_checks`](notebooks/03_final_checks.ipynb) |

**Validation is time-based, never random**, because fraud patterns shift:

| Months | Role |
|---|---|
| 0 to 4 | Training, and all exploration involving the label |
| 5 | Validation: model comparison, feature decisions, cut-off |
| 6 to 7 | Test: scored once, at the end |

## Data

[Bank Account Fraud (BAF) dataset suite](https://github.com/feedzai/bank-account-fraud), Feedzai, NeurIPS 2022. One million synthetic, privacy-preserving bank account applications over 8 months. This project uses `Base.csv`. A plain-English description of every column is in [`docs/columns_in_plain_english.md`](docs/columns_in_plain_english.md).

## Run it

```bash
python3.12 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
# download Base.csv from the dataset's Kaggle page into data/raw/
python scripts/make_figures.py
jupyter lab notebooks/
```

```
src/fraud/       data loading, feature preparation, fraud metrics
notebooks/       analysis, in order
scripts/         figure generation
reports/         model card and figures
docs/            column guide
```
