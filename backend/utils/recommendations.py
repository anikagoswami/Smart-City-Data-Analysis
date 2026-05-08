from __future__ import annotations


def build_recommendations(analytics: dict) -> list[dict]:
    recommendations: list[dict] = []

    aqi_summary = analytics["aqi"]["summary"]
    if aqi_summary["latest_aqi"] >= 150:
        recommendations.append(
            {
                "category": "AQI",
                "severity": "high",
                "title": "Activate pollution control measures",
                "message": "AQI is in an unhealthy range. Prioritize industrial emission checks, construction dust control, and public transport incentives.",
            }
        )
    else:
        recommendations.append(
            {
                "category": "AQI",
                "severity": "moderate",
                "title": "Maintain preventive air quality measures",
                "message": "AQI remains manageable, but targeted monitoring around higher-pollution zones will help keep the trend stable.",
            }
        )

    traffic_summary = analytics["traffic"]["summary"]
    if traffic_summary["peak_cluster_density"] >= 100:
        recommendations.append(
            {
                "category": "Traffic",
                "severity": "high",
                "title": "Optimize routes around high-congestion clusters",
                "message": "Dense traffic clusters show strong congestion pressure. Consider adaptive signaling, alternate routes, and commuter alerts during peak windows.",
            }
        )

    if traffic_summary["forecast_density"] > traffic_summary["average_density"]:
        recommendations.append(
            {
                "category": "Traffic",
                "severity": "moderate",
                "title": "Prepare for rising traffic demand",
                "message": "The LSTM forecast suggests traffic density may rise above the historical average. Transit frequency and incident response readiness should be reviewed.",
            }
        )

    energy_summary = analytics["energy"]["summary"]
    if energy_summary["predicted_peak_consumption"] >= energy_summary["average_consumption"] * 1.15:
        recommendations.append(
            {
                "category": "Energy",
                "severity": "high",
                "title": "Introduce load balancing for demand spikes",
                "message": "Predicted energy peaks exceed the current baseline. Shiftable loads, demand response pricing, and smart metering will reduce grid stress.",
            }
        )

    population_summary = analytics["population"]["summary"]
    if population_summary["growth_rate_percent"] >= 3:
        recommendations.append(
            {
                "category": "Population",
                "severity": "moderate",
                "title": "Expand infrastructure for population growth",
                "message": "The population trend indicates steady growth. Plan phased upgrades for transit, utilities, housing, and healthcare access.",
            }
        )

    if not recommendations:
        recommendations.append(
            {
                "category": "Citywide",
                "severity": "info",
                "title": "Conditions remain stable",
                "message": "The current model outputs do not show critical stress signals. Continue regular monitoring and quarterly planning reviews.",
            }
        )

    return recommendations
