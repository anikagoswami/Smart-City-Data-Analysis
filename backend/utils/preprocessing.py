from __future__ import annotations

from pathlib import Path
from typing import Iterable

import numpy as np
import pandas as pd
from sklearn.preprocessing import MinMaxScaler


def load_csv(path: str | Path, date_columns: Iterable[str] | None = None) -> pd.DataFrame:
    df = pd.read_csv(path)
    if date_columns:
        for column in date_columns:
            if column in df.columns:
                df[column] = pd.to_datetime(df[column], errors="coerce")
    return df


def handle_missing_values(df: pd.DataFrame) -> pd.DataFrame:
    cleaned = df.copy()

    for column in cleaned.columns:
        if pd.api.types.is_datetime64_any_dtype(cleaned[column]):
            cleaned[column] = cleaned[column].fillna(method="ffill").fillna(method="bfill")
        elif pd.api.types.is_numeric_dtype(cleaned[column]):
            cleaned[column] = cleaned[column].fillna(cleaned[column].median())
        else:
            mode = cleaned[column].mode(dropna=True)
            fallback = mode.iloc[0] if not mode.empty else "Unknown"
            cleaned[column] = cleaned[column].fillna(fallback)

    return cleaned


def add_time_features(df: pd.DataFrame, date_column: str) -> pd.DataFrame:
    enriched = df.copy()
    if date_column not in enriched.columns:
        return enriched

    enriched["year"] = enriched[date_column].dt.year
    enriched["month"] = enriched[date_column].dt.month
    enriched["day"] = enriched[date_column].dt.day
    enriched["day_of_year"] = enriched[date_column].dt.dayofyear
    enriched["week"] = enriched[date_column].dt.isocalendar().week.astype(int)
    return enriched


def normalize_columns(df: pd.DataFrame, columns: Iterable[str]) -> tuple[pd.DataFrame, MinMaxScaler]:
    normalized = df.copy()
    scaler = MinMaxScaler()
    selected = [column for column in columns if column in normalized.columns]
    if selected:
        normalized[selected] = scaler.fit_transform(normalized[selected])
    return normalized, scaler


def encode_categoricals(df: pd.DataFrame, exclude: Iterable[str] | None = None) -> pd.DataFrame:
    exclude = set(exclude or [])
    categorical_columns = [
        column
        for column in df.select_dtypes(include=["object", "category"]).columns
        if column not in exclude
    ]
    if not categorical_columns:
        return df.copy()
    return pd.get_dummies(df, columns=categorical_columns, drop_first=False)


def safe_numeric_frame(df: pd.DataFrame) -> pd.DataFrame:
    numeric = df.copy()
    for column in numeric.columns:
        if not pd.api.types.is_numeric_dtype(numeric[column]):
            numeric[column] = pd.factorize(numeric[column])[0]
    return numeric.replace([np.inf, -np.inf], np.nan).fillna(0)

