from __future__ import annotations

from pathlib import Path

import pandas as pd
from xgboost import XGBRegressor

from utils.evaluation import classify_aqi_levels, weighted_classification_metrics
from utils.preprocessing import add_time_features, handle_missing_values, load_csv


DATA_FILE = Path(__file__).resolve().parents[2] / 'data' / 'aqi.csv'


def train(data_path: str | Path = DATA_FILE) -> dict:
    raw = load_csv(data_path, date_columns=['Date'])
    raw = handle_missing_values(raw)
    city_daily = (
        raw.groupby('Date', as_index=False)[
            ['PM2.5', 'PM10', 'NO', 'NO2', 'NOx', 'NH3', 'CO', 'SO2', 'O3', 'AQI']
        ]
        .mean()
        .sort_values('Date')
    )
    enriched = add_time_features(city_daily, 'Date')
    enriched['date_ordinal'] = enriched['Date'].map(pd.Timestamp.toordinal)

    features = enriched[
        ['PM2.5', 'PM10', 'NO', 'NO2', 'NOx', 'NH3', 'CO', 'SO2', 'O3', 'year', 'month', 'day_of_year', 'date_ordinal']
    ]
    target = enriched['AQI']

    model = XGBRegressor(
        n_estimators=300,
        max_depth=5,
        learning_rate=0.05,
        subsample=0.9,
        colsample_bytree=0.9,
        objective='reg:squarederror',
        random_state=42,
    )
    model.fit(features, target)

    enriched['predicted_aqi'] = model.predict(features)
    evaluation = weighted_classification_metrics(
        classify_aqi_levels(enriched['AQI']),
        classify_aqi_levels(enriched['predicted_aqi']),
    )
    evaluation['evaluation_method'] = 'Weighted classification metrics computed from AQI condition bands.'

    future_dates = pd.date_range(enriched['Date'].max() + pd.Timedelta(days=1), periods=30, freq='D')
    recent_mean = enriched[['PM2.5', 'PM10', 'NO', 'NO2', 'NOx', 'NH3', 'CO', 'SO2', 'O3']].tail(30).mean()
    future = pd.DataFrame({'Date': future_dates})
    future = add_time_features(future, 'Date')
    future['date_ordinal'] = future['Date'].map(pd.Timestamp.toordinal)
    for column, value in recent_mean.items():
        future[column] = value
    future['predicted_aqi'] = model.predict(
        future[['PM2.5', 'PM10', 'NO', 'NO2', 'NOx', 'NH3', 'CO', 'SO2', 'O3', 'year', 'month', 'day_of_year', 'date_ordinal']]
    )

    return {
        'model': model,
        'historical': enriched[['Date', 'AQI', 'predicted_aqi']],
        'forecast': future[['Date', 'predicted_aqi']],
        'summary': {
            'latest_aqi': round(float(enriched['AQI'].iloc[-1]), 2),
            'forecast_aqi': round(float(future['predicted_aqi'].iloc[-1]), 2),
        },
        'evaluation': evaluation,
    }


def predict(trained: dict) -> list[dict]:
    return trained['forecast'].assign(Date=lambda frame: frame['Date'].dt.strftime('%Y-%m-%d')).to_dict(orient='records')
