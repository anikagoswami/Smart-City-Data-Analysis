# GreenCity Intelligence Platform

GreenCity Intelligence Platform is a full-stack urban analytics project that combines Flask, Dash, Plotly, and machine learning models to analyze traffic, air quality, energy consumption, and population trends from CSV datasets.

## Project structure

```text
GreenCity/
|-- data/
|   |-- traffic.csv
|   |-- aqi.csv
|   |-- population.csv
|   |-- energy.csv
|-- backend/
|   |-- app.py
|   |-- models/
|   |   |-- traffic_model.py
|   |   |-- energy_model.py
|   |   |-- population_model.py
|   |   |-- aqi_model.py
|   |-- utils/
|   |   |-- preprocessing.py
|   |   |-- recommendations.py
|-- frontend/
|   |-- index.html
|   |-- dashboard.html
|   |-- styles.css
|   |-- script.js
|-- requirements.txt
|-- README.md
```

## Features

- Flask backend that serves API endpoints and frontend pages.
- Dash analytics workspace at `/dash/` with interactive visualizations.
- Population trend forecasting with Linear Regression.
- Energy demand modeling with Random Forest Regressor.
- Traffic clustering with KMeans and time-series forecasting with TensorFlow LSTM.
- AQI forecasting with XGBoost Regressor.
- Rule-based and model-assisted recommendations for city planners.

## Data handling

The preprocessing layer uses `pandas` and `numpy` for:

- Missing value treatment using median or mode imputation.
- Date parsing for AQI data.
- Scaling and normalization where needed.
- Categorical encoding for model-ready features.

## Model notes

### Population model

The provided population dataset is citizen-level and does not include an explicit time column. The model creates yearly cohorts from ordered citizen records and derives a city population estimate trend before fitting Linear Regression. This keeps the application aligned with the supplied dataset while still producing a growth forecast.

### Energy model

Random Forest Regressor learns energy consumption from building type, occupancy, appliances, temperature, and day-of-week patterns. The project also derives a predicted demand figure for dashboard planning.

### Traffic model

KMeans identifies traffic behavior clusters using density, speed, weather, wait time, stress, and road quality indicators. An LSTM uses sequential traffic observations to forecast future traffic density.

### AQI model

AQI data is aggregated by date and modeled with XGBoost using pollutant measurements plus time features. The app produces both a historical fit and a 30-day forecast.

## API endpoints

- `/traffic`
- `/energy`
- `/population`
- `/aqi`
- `/recommendations`
- `/dash/`

## Setup

1. Create and activate a virtual environment.
2. Install dependencies:

```bash
pip install -r requirements.txt
```

3. Run the backend:

```bash
cd backend
python app.py
```

4. Open the application in a browser:

- Landing page: `http://127.0.0.1:8050/`
- Dashboard page: `http://127.0.0.1:8050/dashboard.html`
- Dash analytics: `http://127.0.0.1:8050/dash/`

## Frontend behavior

- `index.html` is the branded landing page.
- `dashboard.html` is the operational dashboard with buttons for Traffic, Energy, Population, AQI, and AI Recommendations.
- Charts are rendered with Plotly and can be downloaded from the dashboard in `PNG`, `JPG`, or `JPEG` format.

## Recommendation engine

Recommendations are intentionally not chat-based. The system merges threshold checks with model summaries, for example:

- High AQI triggers pollution-control guidance.
- High traffic density clusters trigger route optimization guidance.
- High predicted energy demand triggers load-balancing guidance.
- Strong population growth triggers infrastructure expansion guidance.

## Running in production

For production deployment, disable Flask debug mode, externalize configuration, persist trained models if startup time becomes important, and serve the Flask app behind a production WSGI server such as Gunicorn or Waitress.
