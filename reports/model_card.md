# Model card: account-opening fraud model

## Overview
| | |
|---|---|
| Task | Score bank account applications for fraud risk; high scores are sent for an extra identity check |
| Model | LightGBM gradient boosting, 400 trees, learning rate 0.05, 31 leaves, min 200 samples per leaf |
| Inputs | 26 application features plus 6 missing-value flags and 1 engineered feature (`high_limit_top_income`); bank-traffic features (`velocity_*`) excluded |
| Output | Risk score from 0 to 1; flag if score ≥ 0.0303 |
| Training data | BAF `Base.csv`, months 0 to 4 (675,666 applications, 1.00% fraud) |

## Intended use
Prioritizing applications for **step-up verification** (ID document, one-time code), not automatic decline. At the chosen cut-off about 11% of flagged applications are fraudulent, so a flag must not be treated as a fraud determination.

**Not intended for:** credit decisions, automatic rejection, or use on populations unlike the training data.

## Evaluation
Validation on month 5; final test on months 6 and 7, scored once with the cut-off fixed in advance.

| Metric | Validation (month 5) | Test (months 6 to 7) |
|---|---|---|
| Fraud caught (recall) | 53.4% | 55.8% |
| Genuine applicants flagged (FPR) | 5.0% | 5.3% |
| Precision | 11.3% | 13.1% |
| PR-AUC | 0.183 | 0.193 |

**Cut-off choice:** a 5% friction budget. With assumed costs of $2,000 per missed fraud and $50 per extra check, the cost-minimizing cut-off is about 6% cheaper but flags 9.5% of genuine applicants. The budget-based cut-off was preferred because the cost of friction is uncertain and customer churn is not priced in.

**Explainability:** per-application reason codes from SHAP (TreeExplainer). Most influential features overall: device type, valid home phone, housing status, existing cards with the bank, previous-address history.

## Fairness
Share of **genuine** applicants flagged, at the chosen cut-off:

| Age group | Validation | Test |
|---|---|---|
| Under 50 | 3.7% | 3.9% |
| 50 and over | 11.4% | 12.7% |
| Ratio | 3.1x | 3.3x |

Fraud rates genuinely rise with applicant age in this data, which the model learns. Removing `customer_age` reduces the validation ratio to 2.2x at a cost of 0.5 points of recall; the remaining disparity comes from correlated features. **Status: unresolved.** Options before any deployment: remove age, group-specific cut-offs, or a constrained model, each reviewed against applicable fair-lending requirements.

## Limitations
- Synthetic data: patterns are realistic but not from a real institution.
- Labels are assumed complete; in production, fraud labels arrive weeks late, so recent months are under-labeled.
- Several categorical features are anonymized codes, limiting interpretation of reason codes.
- Costs used for the cut-off analysis are assumptions.
- The model is static; fraud is adversarial and the model will degrade without retraining.

## Monitoring plan
- **Weekly:** feature drift (PSI) on all inputs and on the score distribution; alert at PSI > 0.25.
- **Monthly, as labels mature:** recall, precision and FPR at the fixed cut-off; flagged-rate gap by age group.
- **Retraining:** scheduled monthly or quarterly on recent data, deployed only if a challenger beats the current model on a recent held-out month.
- **Fast response:** rules for emerging attack patterns between retrains.
