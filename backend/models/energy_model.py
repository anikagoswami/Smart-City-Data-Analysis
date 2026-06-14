from __future__ import annotations

from pathlib import Path

import pandas as pd
from sklearn.ensemble import RandomForestRegressor

from utils.evaluation import evaluate_from_binned_targets
from utils.preprocessing import encode_categoricals, handle_missing_values, load_csv


DATA_FILE = Path(__file__).resolve().parents[2] / 'data' / 'energy.csv'


def train(data_path: str | Path = DATA_FILE) -> dict:
    raw = handle_missing_values(load_csv(data_path))
    encoded = encode_categoricals(raw)

    X = encoded.drop(columns=['Energy Consumption'])
    y = encoded['Energy Consumption']

    model = RandomForestRegressor(n_estimators=200, random_state=42)
    model.fit(X, y)

    predictions = raw.copy()
    predictions['predicted_energy_consumption'] = model.predict(X)
    predictions['predicted_energy_demand'] = predictions['predicted_energy_consumption'] * 1.08
    evaluation = evaluate_from_binned_targets(
        predictions['Energy Consumption'],
        predictions['predicted_energy_consumption'],
    )

    by_building = (
        predictions.groupby('Building Type', as_index=False)[
            ['Energy Consumption', 'predicted_energy_consumption', 'predicted_energy_demand']
        ]
        .mean()
        .round(2)
    )

    return {
        'model': model,
        'feature_columns': X.columns.tolist(),
        'records': predictions,
        'building_summary': by_building,
        'summary': {
            'average_consumption': round(float(predictions['Energy Consumption'].mean()), 2),
            'predicted_peak_consumption': round(float(predictions['predicted_energy_demand'].max()), 2),
        },
        'evaluation': evaluation,
    }


def predict(trained: dict) -> list[dict]:
    return trained['building_summary'].to_dict(orient='records')
