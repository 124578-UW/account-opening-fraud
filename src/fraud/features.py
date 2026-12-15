"""Feature preparation shared by all models."""
import numpy as np
import pandas as pd
from sklearn.preprocessing import StandardScaler

from .data import TARGET

BUSY_BANK = ["velocity_6h", "velocity_24h", "velocity_4w"]  # bank-wide traffic, not the applicant


def add_features(df: pd.DataFrame) -> pd.DataFrame:
    """Hand-built clues on top of the raw columns."""
    df = df.copy()
    # Big credit limit requested by someone in a top income bracket (15x average fraud rate in training data)
    df["high_limit_top_income"] = ((df.proposed_credit_limit > 1500) & (df.income >= 0.8)).astype("int8")
    return df


def columns(df: pd.DataFrame, drop_busy_bank: bool = False) -> list[str]:
    drop = {TARGET, "month"} | (set(BUSY_BANK) if drop_busy_bank else set())
    return [c for c in df.columns if c not in drop]


class LinearPrep:
    """One-hot categories, fill blanks with the training median, scale. Fit on training rows only."""

    def fit(self, X: pd.DataFrame):
        d = pd.get_dummies(X, dtype=float)
        self.cols, self.median = d.columns, d.median()
        self.scaler = StandardScaler().fit(d.fillna(self.median))
        return self

    def transform(self, X: pd.DataFrame) -> np.ndarray:
        d = pd.get_dummies(X, dtype=float).reindex(columns=self.cols, fill_value=0)
        return self.scaler.transform(d.fillna(self.median))
