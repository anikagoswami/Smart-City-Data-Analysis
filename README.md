# GreenCity Intelligence Platform

GreenCity is a full-stack urban analytics platform that reads real city datasets and displays insights across traffic, energy consumption, air quality, and population growth. It uses machine learning models to identify patterns and forecast trends, and presents everything through an interactive dashboard with charts and AI-generated recommendations for city planners.

---

## What it does

- **Traffic** — Clusters traffic behaviour into groups using KMeans, then forecasts future traffic density with an LSTM model. The dashboard shows cluster distribution, average density per cluster, and speed metrics.
- **Energy** — Predicts energy consumption per building type using a Random Forest model. Shows actual consumption vs. predicted demand side by side.
- **Population** — Builds a population growth timeline from citizen-level data and forecasts the next 5 years using Linear Regression.
- **AQI (Air Quality)** — Aggregates daily pollutant readings and forecasts AQI for the next 30 days using XGBoost. Shows historical trends alongside the forecast.
- **AI Recommendations** — Combines rule-based threshold checks with model outputs to generate actionable guidance (e.g. high AQI triggers pollution-control advice, high traffic density triggers route optimization advice).

---

## Project structure

```
GreenCity/
├── data/
│   ├── traffic.csv
│   ├── aqi.csv
│   ├── population.csv
│   └── energy.csv
├── backend/
│   ├── app.py
│   ├── models/
│   │   ├── traffic_model.py
│   │   ├── energy_model.py
│   │   ├── population_model.py
│   │   └── aqi_model.py
│   └── utils/
│       ├── preprocessing.py
│       ├── evaluation.py
│       └── recommendations.py
├── frontend/
│   ├── index.html
│   ├── dashboard.html
│   ├── styles.css
│   └── script.js
├── requirements.txt
└── README.md
```

---

## Tech stack

| Layer | Technology |
|---|---|
| Backend | Python, Flask |
| Analytics workspace | Dash (Plotly) |
| ML models | scikit-learn, TensorFlow/Keras, XGBoost |
| Data processing | pandas, NumPy |
| Frontend charts | Plotly.js |
| Styling | Custom CSS |

---

## Setup and running

**1. Clone the repository**
```bash
git clone https://github.com/YOUR_USERNAME/GreenCity.git
cd GreenCity
```

**2. Create and activate a virtual environment**
```bash
python3 -m venv venv
source venv/bin/activate
```

**3. Install dependencies**
```bash
pip install -r requirements.txt
```

**4. Run the app**
```bash
python backend/app.py
```

**5. Open in your browser**

| Page | URL |
|---|---|
| Landing page | http://localhost:8050 |
| Dashboard | http://localhost:8050/dashboard.html |
| Dash analytics workspace | http://localhost:8050/dash/ |

---

## API endpoints

| Endpoint | Description |
|---|---|
| `GET /traffic` | Cluster data, summaries, and density forecast |
| `GET /energy` | Building-level consumption and demand predictions |
| `GET /population` | Historical estimates and 5-year forecast |
| `GET /aqi` | Historical AQI readings and 30-day forecast |
| `GET /recommendations` | AI-generated city planning recommendations |
| `GET /dash/` | Interactive Dash analytics workspace |

---

## Models

### Traffic
KMeans (4 clusters) groups road segments by density, speed, weather, signal wait time, and road quality. A TensorFlow LSTM then forecasts future traffic density using a 12-step sliding window over sequential observations.

### Energy
Random Forest Regressor trained on building type, occupancy, appliances, temperature, and day-of-week features. A 1.08× scaling factor derives a peak demand figure for planning purposes.

### Population
The dataset is citizen-level with no explicit time column. The model creates yearly cohorts by grouping ordered citizen records, builds a city population estimate incorporating energy use, carbon footprint, and transport usage, then fits a Linear Regression to project forward 5 years.

### AQI
Daily pollutant readings (PM2.5, PM10, NO, NO2, CO, SO2, O3, etc.) are aggregated by date and used to train an XGBoost Regressor with time features (month, day of year, date ordinal). The 30-day forecast uses the rolling mean of the most recent 30 days of pollutant readings as input.

---

## Recommendation engine

The recommendation engine does not use a chat model. It combines:
- **Threshold checks** — flags when AQI, traffic density, energy demand, or population growth exceed defined limits
- **Model summaries** — pulls forecast values from each ML model to provide context

Example triggers:
- AQI above moderate threshold → pollution-control and green-zone guidance
- High-density traffic cluster → route optimisation and signal timing guidance
- Peak energy demand spike → load-balancing and renewable integration guidance
- Strong population growth forecast → infrastructure expansion guidance

---

## Exporting charts

From the dashboard, any chart can be downloaded using the export button. Supported formats: **PNG**, **JPG**, **JPEG**.
