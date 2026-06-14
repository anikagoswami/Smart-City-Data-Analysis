from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.cluster import KMeans
from sklearn.preprocessing import MinMaxScaler
from tensorflow import keras

from utils.evaluation import evaluate_from_binned_targets
from utils.preprocessing import handle_missing_values, load_csv


DATA_FILE = Path(__file__).resolve().parents[2] / 'data' / 'traffic.csv'


def _build_sequences(values: np.ndarray, window_size: int) -> tuple[np.ndarray, np.ndarray]:
    X_seq, y_seq = [], []
    for index in range(len(values) - window_size):
        X_seq.append(values[index : index + window_size])
        y_seq.append(values[index + window_size, 0])
    return np.array(X_seq), np.array(y_seq)


def train(data_path: str | Path = DATA_FILE) -> dict:
    raw = handle_missing_values(load_csv(data_path))
    sampled = raw.sample(n=min(8000, len(raw)), random_state=42).reset_index(drop=True)

    clustering_frame = pd.get_dummies(
        sampled[
            [
                'traffic_density',
                'horn_events_per_min',
                'avg_speed',
                'signal_wait_time',
                'weather_condition',
                'road_quality_score',
                'driver_experience_level',
                'stress_index',
            ]
        ],
        drop_first=False,
    )
    cluster_scaler = MinMaxScaler()
    clustering_values = cluster_scaler.fit_transform(clustering_frame)

    kmeans = KMeans(n_clusters=4, n_init=10, random_state=42)
    sampled['cluster'] = kmeans.fit_predict(clustering_values)

    cluster_summary = (
        sampled.groupby('cluster', as_index=False)[['traffic_density', 'avg_speed', 'stress_index']]
        .mean()
        .round(2)
    )

    sequence_frame = raw[
        ['traffic_density', 'horn_events_per_min', 'avg_speed', 'signal_wait_time', 'stress_index']
    ].head(2500)
    sequence_scaler = MinMaxScaler()
    sequence_values = sequence_scaler.fit_transform(sequence_frame)

    window_size = 12
    X_seq, y_seq = _build_sequences(sequence_values, window_size)
    X_seq = X_seq.reshape((X_seq.shape[0], X_seq.shape[1], X_seq.shape[2]))

    lstm_model = keras.Sequential(
        [
            keras.layers.Input(shape=(window_size, X_seq.shape[2])),
            keras.layers.LSTM(32, activation='tanh'),
            keras.layers.Dense(16, activation='relu'),
            keras.layers.Dense(1),
        ]
    )
    lstm_model.compile(optimizer='adam', loss='mse')
    lstm_model.fit(X_seq, y_seq, epochs=5, batch_size=32, verbose=0)

    in_sample_scaled = lstm_model.predict(X_seq, verbose=0).flatten()
    predictor_stub = np.zeros((len(in_sample_scaled), sequence_values.shape[1]))
    predictor_stub[:, 0] = in_sample_scaled
    in_sample_density = sequence_scaler.inverse_transform(predictor_stub)[:, 0]

    history = sequence_frame.iloc[window_size:].copy().reset_index(drop=True)
    history['predicted_density'] = np.round(in_sample_density, 2)
    history['observation'] = np.arange(len(history))
    evaluation = evaluate_from_binned_targets(
        history['traffic_density'],
        history['predicted_density'],
    )

    rolling_window = sequence_values[-window_size:].copy()
    future_predictions = []
    for step in range(12):
        next_scaled = lstm_model.predict(rolling_window.reshape(1, window_size, sequence_values.shape[1]), verbose=0)[0][0]
        next_stub = np.zeros((1, sequence_values.shape[1]))
        next_stub[0, 0] = next_scaled
        next_density = sequence_scaler.inverse_transform(next_stub)[0, 0]
        future_predictions.append({'step': step + 1, 'predicted_density': round(float(next_density), 2)})
        next_row = rolling_window[-1].copy()
        next_row[0] = next_scaled
        rolling_window = np.vstack([rolling_window[1:], next_row])

    return {
        'cluster_model': kmeans,
        'cluster_data': sampled,
        'cluster_summary': cluster_summary,
        'lstm_model': lstm_model,
        'traffic_forecast': history,
        'future_forecast': future_predictions,
        'summary': {
            'average_density': round(float(raw['traffic_density'].mean()), 2),
            'peak_cluster_density': round(float(cluster_summary['traffic_density'].max()), 2),
            'forecast_density': round(float(future_predictions[-1]['predicted_density']), 2),
        },
        'evaluation': evaluation,
    }


def predict(trained: dict) -> dict:
    return {
        'clusters': trained['cluster_summary'].to_dict(orient='records'),
        'forecast': trained['future_forecast'],
    }
