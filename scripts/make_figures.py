"""Rebuild the figures used in the README and case study: python scripts/make_figures.py"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

import lightgbm as lgb
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import shap

from fraud.data import TARGET, load, split
from fraud.evaluate import recall_at_fpr, threshold_at_fpr
from fraud.features import add_features, columns

OUT = ROOT / "reports" / "figures"
RED, GREY, BLUE = "#c0392b", "#9aa0a6", "#2f6fb0"
plt.rcParams.update({"font.size": 11, "axes.spines.top": False, "axes.spines.right": False})

df = add_features(load())
cols = columns(df, drop_busy_bank=True)
train, valid = split(df, "train"), split(df, "valid")
model = lgb.LGBMClassifier(n_estimators=400, learning_rate=0.05, num_leaves=31, min_child_samples=200,
                           verbose=-1, random_state=0).fit(train[cols], train[TARGET])

# 1. Fraud caught by month at a 5% friction budget
monthly = [100 * recall_at_fpr(d[TARGET].values, model.predict_proba(d[cols])[:, 1])
           for d in (df[df.month == m] for m in range(8))]
fig, ax = plt.subplots(figsize=(7, 3.2))
ax.bar(range(8), monthly, color=[GREY] * 5 + [BLUE] + [RED] * 2)
for m, v in enumerate(monthly):
    ax.text(m, v + 1, f"{v:.0f}%", ha="center", fontsize=9)
ax.set_xticks(range(8), [f"M{m}" for m in range(8)])
ax.set_ylabel("fraud caught (%)"); ax.set_ylim(0, 90)
ax.set_title("Fraud caught at a 5% friction budget, by month", loc="left")
ax.legend(handles=[plt.Rectangle((0, 0), 1, 1, color=c) for c in (GREY, BLUE, RED)],
          labels=["trained on", "validation", "held-out test"], frameon=False, fontsize=9, loc="upper right")
fig.tight_layout(); fig.savefig(OUT / "fraud_caught_by_month.png", dpi=200)

# 2. What the model relies on (mean |SHAP|, validation sample)
PLAIN = {"housing_status": "Housing status", "device_os": "Device type", "prev_address_months_count_missing": "No previous address on file",
         "proposed_credit_limit": "Credit limit requested", "credit_risk_score": "Bank's credit risk score",
         "current_address_months_count": "Months at current address", "has_other_cards": "Has other cards with bank",
         "keep_alive_session": 'Chose "stay logged in"', "phone_home_valid": "Valid home phone", "income": "Income bracket",
         "name_email_similarity": "Email matches name", "customer_age": "Age", "payment_type": "Payment plan",
         "employment_status": "Employment status", "date_of_birth_distinct_emails_4w": "Emails seen with same birthday",
         "bank_branch_count_8w": "Applications at same branch", "prev_address_months_count": "Months at previous address",
         "email_is_free": "Free email address", "bank_months_count": "Age of previous bank account", "zip_count_4w": "Applications from same zip"}
sample = valid[cols].sample(20000, random_state=0)
sv = shap.TreeExplainer(model).shap_values(sample)
sv = sv[1] if isinstance(sv, list) else sv
imp = pd.Series(np.abs(sv).mean(0), index=cols).sort_values().tail(10)
fig, ax = plt.subplots(figsize=(7, 3.6))
ax.barh([PLAIN.get(c, c) for c in imp.index], imp.values, color=RED)
ax.set_xlabel("average influence on the risk score"); ax.set_title("What the model relies on most", loc="left")
fig.tight_layout(); fig.savefig(OUT / "top_signals.png", dpi=200)

# 3. Genuine applicants sent for a check, by age, at the 5% cut-off (validation)
t = threshold_at_fpr(valid[TARGET].values, model.predict_proba(valid[cols])[:, 1])
good = valid[valid[TARGET] == 0]
rate = 100 * (model.predict_proba(good[cols])[:, 1] >= t)
by_age = pd.Series(rate, index=good.customer_age.values).groupby(level=0).mean()
fig, ax = plt.subplots(figsize=(7, 3))
ax.bar([f"{a}s" for a in by_age.index], by_age.values, color=RED); ax.axhline(5, ls="--", color="black", lw=1)
ax.set_ylabel("% sent for a check"); ax.set_title("Genuine applicants sent for a check, by age (dashed = 5% overall)", loc="left")
fig.tight_layout(); fig.savefig(OUT / "fairness_by_age.png", dpi=200)
print("figures written to", OUT)
