"""Loading and basic cleaning for the BAF Base dataset."""
from pathlib import Path

import numpy as np
import pandas as pd

RAW = Path(__file__).resolve().parents[2] / "data" / "raw" / "Base.csv"
TARGET = "fraud_bool"

# Columns where the dataset encodes "unknown" as a negative number.
MISSING_CODED = {
    "prev_address_months_count": "negative",
    "current_address_months_count": "negative",
    "bank_months_count": "negative",
    "session_length_in_minutes": "negative",
    "device_distinct_emails_8w": "negative",
    "intended_balcon_amount": "negative",
}
DROP = ["device_fraud_count"]  # constant 0 in Base.csv

SPLITS = {"train": range(0, 5), "valid": [5], "test": [6, 7]}


def load(raw: bool = False) -> pd.DataFrame:
    """Load Base.csv. Text columns become categories.

    raw=False also replaces negative 'unknown' codes with NaN and adds a
    `<col>_missing` 0/1 flag for each, and drops constant columns.
    """
    df = pd.read_csv(RAW)
    for c in df.columns:
        if pd.api.types.is_string_dtype(df[c]):
            df[c] = df[c].astype("category")
    if raw:
        return df
    for c in MISSING_CODED:
        unknown = df[c] < 0
        df[f"{c}_missing"] = unknown.astype("int8")
        df.loc[unknown, c] = np.nan
    return df.drop(columns=DROP)


def split(df: pd.DataFrame, name: str) -> pd.DataFrame:
    return df[df["month"].isin(SPLITS[name])]
