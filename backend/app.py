from __future__ import annotations

import json
import sys
from pathlib import Path

import dash
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from dash import Input, Output, dcc, html
from flask import Flask, jsonify, send_from_directory

CURRENT_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = CURRENT_DIR.parent
FRONTEND_DIR = PROJECT_ROOT / "frontend"

if str(CURRENT_DIR) not in sys.path:
    sys.path.append(str(CURRENT_DIR))

from models.aqi_model import predict as predict_aqi
from models.aqi_model import train as train_aqi
from models.energy_model import predict as predict_energy
from models.energy_model import train as train_energy
from models.population_model import predict as predict_population
from models.population_model import train as train_population
from models.traffic_model import predict as predict_traffic
from models.traffic_model import train as train_traffic
from utils.recommendations import build_recommendations


COLORWAY = ["#79E381", "#48C353", "#009CD1", "#63CFEA"]
GRAPH_CONFIG = {
    "displaylogo": False,
    "toImageButtonOptions": {"format": "png", "filename": "greencity-visual", "scale": 2},
}

server = Flask(__name__, static_folder=str(FRONTEND_DIR), static_url_path="")


def _json_ready_records(df: pd.DataFrame) -> list[dict]:
    records = df.copy()
    for column in records.columns:
        if pd.api.types.is_datetime64_any_dtype(records[column]):
            records[column] = records[column].dt.strftime("%Y-%m-%d")
    return json.loads(records.to_json(orient="records"))


def generate_analytics() -> dict:
    population = train_population()
    energy = train_energy()
    traffic = train_traffic()
    aqi = train_aqi()
    analytics = {
        "population": population,
        "energy": energy,
        "traffic": traffic,
        "aqi": aqi,
    }
    analytics["recommendations"] = build_recommendations(analytics)
    return analytics


ANALYTICS = generate_analytics()


def build_traffic_cluster_figure() -> go.Figure:
    df = ANALYTICS["traffic"]["cluster_data"]
    figure = px.scatter(
        df,
        x="traffic_density",
        y="avg_speed",
        color="cluster",
        size="stress_index",
        color_discrete_sequence=COLORWAY,
        title="Traffic Cluster Distribution",
        labels={"traffic_density": "Traffic Density", "avg_speed": "Average Speed"},
    )
    figure.update_layout(template="plotly_white")
    return figure


def build_traffic_bar_figure() -> go.Figure:
    df = ANALYTICS["traffic"]["cluster_summary"]
    figure = px.bar(
        df,
        x="cluster",
        y="traffic_density",
        color="cluster",
        color_discrete_sequence=COLORWAY,
        title="Average Traffic Density by Cluster",
        labels={"cluster": "Cluster", "traffic_density": "Average Traffic Density"},
    )
    figure.update_layout(template="plotly_white", showlegend=False)
    return figure


def build_energy_consumption_figure() -> go.Figure:
    df = ANALYTICS["energy"]["building_summary"]
    figure = px.bar(
        df,
        x="Building Type",
        y="Energy Consumption",
        color="Building Type",
        color_discrete_sequence=COLORWAY,
        title="Average Energy Consumption by Building Type",
        labels={"Energy Consumption": "Energy Consumption", "Building Type": "Building Type"},
    )
    figure.update_layout(template="plotly_white", showlegend=False)
    return figure


def build_energy_demand_figure() -> go.Figure:
    df = ANALYTICS["energy"]["building_summary"]
    figure = px.bar(
        df,
        x="Building Type",
        y="predicted_energy_demand",
        color="Building Type",
        color_discrete_sequence=COLORWAY,
        title="Predicted Energy Demand by Building Type",
        labels={"predicted_energy_demand": "Predicted Energy Demand", "Building Type": "Building Type"},
    )
    figure.update_layout(template="plotly_white", showlegend=False)
    return figure


def build_population_figure() -> go.Figure:
    historical = ANALYTICS["population"]["historical"]
    forecast = ANALYTICS["population"]["forecast"]

    figure = go.Figure()
    figure.add_trace(
        go.Scatter(
            x=historical["year"],
            y=historical["population_estimate"],
            mode="lines+markers",
            name="Estimated Population",
            line={"color": COLORWAY[0], "width": 3},
        )
    )
    figure.add_trace(
        go.Scatter(
            x=forecast["year"],
            y=forecast["predicted_population"],
            mode="lines+markers",
            name="Forecast Population",
            line={"color": COLORWAY[2], "width": 3, "dash": "dash"},
        )
    )
    figure.update_layout(
        template="plotly_white",
        title="Population Growth Trend",
        xaxis_title="Year",
        yaxis_title="Population Estimate",
    )
    return figure


def build_aqi_figure() -> go.Figure:
    historical = ANALYTICS["aqi"]["historical"]
    forecast = ANALYTICS["aqi"]["forecast"]

    figure = go.Figure()
    figure.add_trace(
        go.Scatter(
            x=historical["Date"],
            y=historical["AQI"],
            mode="lines",
            name="Historical AQI",
            line={"color": COLORWAY[1], "width": 2},
        )
    )
    figure.add_trace(
        go.Scatter(
            x=forecast["Date"],
            y=forecast["predicted_aqi"],
            mode="lines",
            name="Forecast AQI",
            line={"color": COLORWAY[3], "width": 2, "dash": "dot"},
        )
    )
    figure.update_layout(
        template="plotly_white",
        title="AQI Trend",
        xaxis_title="Date",
        yaxis_title="AQI",
    )
    return figure


dash_app = dash.Dash(
    __name__,
    server=server,
    routes_pathname_prefix="/dash/",
    suppress_callback_exceptions=True,
)

dash_app.layout = html.Div(
    style={"fontFamily": "'Libre Baskerville', serif", "backgroundColor": "#f6fbf7", "padding": "24px"},
    children=[
        html.H1("GreenCity Intelligence Platform", style={"color": "#166534", "marginBottom": "8px"}),
        html.P(
            "Interactive city analytics across traffic, energy, population, air quality, and AI recommendations.",
            style={"marginTop": "0", "color": "#14532d"},
        ),
        dcc.Tabs(
            id="analytics-tabs",
            value="traffic",
            colors={"border": "#d1fae5", "primary": "#48C353", "background": "#ffffff"},
            children=[
                dcc.Tab(label="Traffic", value="traffic"),
                dcc.Tab(label="Energy", value="energy"),
                dcc.Tab(label="Population", value="population"),
                dcc.Tab(label="AQI", value="aqi"),
                dcc.Tab(label="Recommendations", value="recommendations"),
            ],
        ),
        html.Div(id="tab-content", style={"marginTop": "18px"}),
    ],
)


@dash_app.callback(Output("tab-content", "children"), Input("analytics-tabs", "value"))
def render_tab(tab_name: str):
    if tab_name == "traffic":
        return html.Div(
            [
                dcc.Graph(figure=build_traffic_cluster_figure(), config=GRAPH_CONFIG),
                dcc.Graph(figure=build_traffic_bar_figure(), config=GRAPH_CONFIG),
            ]
        )
    if tab_name == "energy":
        return html.Div(
            [
                dcc.Graph(figure=build_energy_consumption_figure(), config=GRAPH_CONFIG),
                dcc.Graph(figure=build_energy_demand_figure(), config=GRAPH_CONFIG),
            ]
        )
    if tab_name == "population":
        return dcc.Graph(figure=build_population_figure(), config=GRAPH_CONFIG)
    if tab_name == "aqi":
        return dcc.Graph(figure=build_aqi_figure(), config=GRAPH_CONFIG)
    return html.Div(
        [
            html.Div(
                [
                    html.H3(item["title"], style={"marginBottom": "8px", "color": "#14532d"}),
                    html.P(item["message"], style={"margin": 0, "lineHeight": "1.6"}),
                ],
                style={
                    "backgroundColor": "#ffffff",
                    "borderLeft": f"6px solid {COLORWAY[index % len(COLORWAY)]}",
                    "padding": "18px",
                    "borderRadius": "8px",
                    "boxShadow": "0 8px 20px rgba(0, 0, 0, 0.06)",
                    "marginBottom": "14px",
                },
            )
            for index, item in enumerate(ANALYTICS["recommendations"])
        ]
    )


@server.route("/")
def landing_page():
    return send_from_directory(FRONTEND_DIR, "index.html")


@server.route("/dashboard.html")
def dashboard_page():
    return send_from_directory(FRONTEND_DIR, "dashboard.html")


@server.route("/styles.css")
def stylesheet():
    return send_from_directory(FRONTEND_DIR, "styles.css")


@server.route("/script.js")
def script():
    return send_from_directory(FRONTEND_DIR, "script.js")


@server.route("/traffic")
def traffic_endpoint():
    payload = predict_traffic(ANALYTICS["traffic"])
    payload["cluster_points"] = _json_ready_records(
        ANALYTICS["traffic"]["cluster_data"][["traffic_density", "avg_speed", "stress_index", "cluster"]]
    )
    payload["summary"] = ANALYTICS["traffic"]["summary"]
    payload["evaluation"] = ANALYTICS["traffic"]["evaluation"]
    return jsonify(payload)


@server.route("/energy")
def energy_endpoint():
    payload = {
        "summary": ANALYTICS["energy"]["summary"],
        "building_summary": predict_energy(ANALYTICS["energy"]),
        "evaluation": ANALYTICS["energy"]["evaluation"],
    }
    return jsonify(payload)


@server.route("/population")
def population_endpoint():
    payload = {
        "summary": ANALYTICS["population"]["summary"],
        "historical": _json_ready_records(ANALYTICS["population"]["historical"]),
        "forecast": predict_population(ANALYTICS["population"]),
        "evaluation": ANALYTICS["population"]["evaluation"],
    }
    return jsonify(payload)


@server.route("/aqi")
def aqi_endpoint():
    payload = {
        "summary": ANALYTICS["aqi"]["summary"],
        "historical": _json_ready_records(ANALYTICS["aqi"]["historical"]),
        "forecast": predict_aqi(ANALYTICS["aqi"]),
        "evaluation": ANALYTICS["aqi"]["evaluation"],
    }
    return jsonify(payload)


@server.route("/recommendations")
def recommendations_endpoint():
    return jsonify({"recommendations": ANALYTICS["recommendations"]})


if __name__ == "__main__":
    server.run(debug=True, host="0.0.0.0", port=8050)
