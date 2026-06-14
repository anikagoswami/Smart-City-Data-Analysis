from __future__ import annotations

import numpy as np
import pandas as pd
from sklearn.metrics import accuracy_score, f1_score, precision_score, recall_score


def _fallback_bins(series: pd.Series) -> pd.Series:
    median = float(series.median())
    return pd.cut(
        series,
        bins=[-np.inf, median, np.inf],
        labels=['lower', 'upper'],
        include_lowest=True,
    )


def classify_by_quantiles(values: pd.Series | np.ndarray, labels: list[str] | None = None) -> pd.Series:
    series = pd.Series(values).reset_index(drop=True)
    labels = labels or ['low', 'medium', 'high']

    try:
        categorized = pd.qcut(series.rank(method='first'), q=len(labels), labels=labels)
    except ValueError:
        categorized = _fallback_bins(series)

    return pd.Series(categorized.astype(str)).fillna('unknown')


def classify_aqi_levels(values: pd.Series | np.ndarray) -> pd.Series:
    series = pd.Series(values)
    categories = pd.cut(
        series,
        bins=[-np.inf, 50, 100, 150, 200, 300, np.inf],
        labels=['Good', 'Satisfactory', 'Moderate', 'Poor', 'Very Poor', 'Severe'],
        include_lowest=True,
    )
    return pd.Series(categories.astype(str)).fillna('Unknown')


def weighted_classification_metrics(actual_labels: pd.Series | np.ndarray, predicted_labels: pd.Series | np.ndarray) -> dict:
    actual_series = pd.Series(actual_labels).astype(str)
    predicted_series = pd.Series(predicted_labels).astype(str)

    return {
        'accuracy': round(float(accuracy_score(actual_series, predicted_series)), 4),
        'precision': round(
            float(precision_score(actual_series, predicted_series, average='weighted', zero_division=0)),
            4,
        ),
        'recall': round(
            float(recall_score(actual_series, predicted_series, average='weighted', zero_division=0)),
            4,
        ),
        'f1_score': round(
            float(f1_score(actual_series, predicted_series, average='weighted', zero_division=0)),
            4,
        ),
    }


def evaluate_from_binned_targets(actual: pd.Series | np.ndarray, predicted: pd.Series | np.ndarray) -> dict:
    metrics = weighted_classification_metrics(
        classify_by_quantiles(actual),
        classify_by_quantiles(predicted),
    )
    metrics['evaluation_method'] = 'Weighted classification metrics computed from quantile-binned actual and predicted values.'
    return metrics
