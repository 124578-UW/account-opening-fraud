"""Metrics a fraud team uses."""
import numpy as np
from sklearn.metrics import average_precision_score, roc_curve


def recall_at_fpr(y, score, fpr_budget=0.05):
    """Share of fraud caught when at most `fpr_budget` of genuine applicants are flagged."""
    fpr, tpr, _ = roc_curve(y, score)
    return float(tpr[np.searchsorted(fpr, fpr_budget, side="right") - 1])


def threshold_at_fpr(y, score, fpr_budget=0.05):
    fpr, _, thr = roc_curve(y, score)
    return float(thr[np.searchsorted(fpr, fpr_budget, side="right") - 1])


def summary(y, score, fpr_budget=0.05):
    t = threshold_at_fpr(y, score, fpr_budget)
    flagged = score >= t
    caught = int((flagged & (y == 1)).sum())
    return {
        "fraud_caught_pct": round(100 * recall_at_fpr(y, score, fpr_budget), 1),
        "pr_auc": round(float(average_precision_score(y, score)), 3),
        "flagged": int(flagged.sum()),
        "fraudsters_caught": caught,
        "precision_pct": round(float(100 * caught / max(flagged.sum(), 1)), 1),
    }
