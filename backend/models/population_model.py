from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.linear_model import LinearRegression

from utils.evaluation import evaluate_from_binned_targets
from utils.preprocessing import handle_missing_values, load_csv


DATA_FILE = Path(__file__).resolve().parents[2] / 'data' / 'population.csv'


def _build_population_timeseries(df: pd.DataFrame) -> pd.DataFrame:
    ordered = df.sort_values('Citizen_ID').reset_index(drop=True)
    ordered['cohort'] = ordered.index // 50
    grouped = ordered.groupby('cohort').agg(
        residents=('Citizen_ID', 'count'),
        energy_use=('Home_Energy_Consumption_kWh', 'mean'),
        carbon=('Carbon_Footprint_kgCO2', 'mean'),
        transport_usage=('Charging_Station_Usage', 'sum'),
    )
    grouped = grouped.reset_index(drop=True)
    grouped['year'] = np.arange(2014, 2014 + len(grouped))

    cumulative_growth = grouped['residents'].cumsum()
    sustainability_adjustment = (
        grouped['energy_use'] * 18 + grouped['transport_usage'] * 4 - grouped['carbon'] * 0.2
    )
    grouped['population_estimate'] = 50000 + cumulative_growth * 22 + sustainability_adjustment.cumsum()
    return grouped[['year', 'population_estimate']]


def train(data_path: str | Path = DATA_FILE) -> dict:
    df = handle_missing_values(load_csv(data_path))
    timeseries = _build_population_timeseries(df)

    X = timeseries[['year']]
    y = timeseries['population_estimate']

    model = LinearRegression()
    model.fit(X, y)

    timeseries['predicted_population'] = model.predict(X)
    evaluation = evaluate_from_binned_targets(
        timeseries['population_estimate'],
        timeseries['predicted_population'],
    )

    future_years = np.arange(timeseries['year'].max() + 1, timeseries['year'].max() + 6)
    forecast = pd.DataFrame({'year': future_years})
    forecast['predicted_population'] = model.predict(forecast[['year']])

    return {
        'model': model,
        'historical': timeseries,
        'forecast': forecast,
        'summary': {
            'latest_population': round(float(timeseries['population_estimate'].iloc[-1]), 2),
            'forecast_population': round(float(forecast['predicted_population'].iloc[-1]), 2),
            'growth_rate_percent': round(
                float(
                    (forecast['predicted_population'].iloc[-1] - timeseries['population_estimate'].iloc[-1])
                    / timeseries['population_estimate'].iloc[-1]
                    * 100
                ),
                2,
            ),
        },
        'evaluation': evaluation,
    }


def predict(trained: dict, years: list[int] | None = None) -> list[dict]:
    model: LinearRegression = trained['model']
    if years is None:
        years = trained['forecast']['year'].tolist()

    future = pd.DataFrame({'year': years})
    future['predicted_population'] = model.predict(future[['year']])
    return future.to_dict(orient='records')
