const state = {
  currentView: "traffic",
  latestPrimaryFigure: null,
};

const chartConfig = {
  responsive: true,
  displaylogo: false,
};

const viewMeta = {
  traffic: {
    title: "Traffic Analytics",
    subtitle: "Cluster-level mobility patterns and predicted traffic density from dataset.",
  },
  energy: {
    title: "Energy Analytics",
    subtitle: "Consumption baselines and projected demand by building type.",
  },
  population: {
    title: "Population Analytics",
    subtitle: "Estimated population growth trajectory and 5-year forecast.",
  },
  aqi: {
    title: "AQI Analytics",
    subtitle: "Historical AQI levels and 30-day forecast trend.",
  },
  recommendations: {
    title: "AI Recommendations",
    subtitle: "Operational recommendations generated from model summaries and rule checks.",
  },
};

async function fetchJSON(url) {
  const response = await fetch(url);
  if (!response.ok) {
    throw new Error(`Request failed for ${url}`);
  }
  return response.json();
}

function updatePanelText(view) {
  document.getElementById("panel-title").textContent = viewMeta[view].title;
  document.getElementById("panel-subtitle").textContent = viewMeta[view].subtitle;
  document.getElementById("export-controls").style.visibility =
    view === "recommendations" ? "hidden" : "visible";
}

function renderMetrics(items) {
  const host = document.getElementById("metric-cards");
  host.innerHTML = items
    .map(
      (item) => `
        <article class="metric-card ${item.accent || ""}">
          <h3>${item.label}</h3>
          <strong>${item.value}</strong>
          <p>${item.note}</p>
        </article>
      `
    )
    .join("");
}

function renderInsights(items) {
  const host = document.getElementById("insight-list");
  host.innerHTML = items
    .map(
      (item) => `
        <article class="insight-card severity-${item.severity}">
          <h3>${item.title}</h3>
          <p>${item.message}</p>
        </article>
      `
    )
    .join("");
}

function plot(targetId, figure) {
  state.latestPrimaryFigure = targetId === "chart-primary" ? figure : state.latestPrimaryFigure;
  return Plotly.newPlot(targetId, figure.data, figure.layout, chartConfig);
}


async function loadTraffic() {
  const data = await fetchJSON("/traffic");
  updatePanelText("traffic");

  const clusterFigure = {
    data: [
      {
        type: "scatter",
        mode: "markers",
        x: data.cluster_points.map((point) => point.traffic_density),
        y: data.cluster_points.map((point) => point.avg_speed),
        text: data.cluster_points.map((point) => `Cluster ${point.cluster}`),
        marker: {
          size: data.cluster_points.map((point) => Math.max(point.stress_index / 3, 8)),
          color: data.cluster_points.map((point) => point.cluster),
          colorscale: [
            [0, "#79E381"],
            [0.33, "#48C353"],
            [0.66, "#009CD1"],
            [1, "#63CFEA"],
          ],
          opacity: 0.78,
        },
      },
    ],
    layout: {
      title: "Traffic Cluster Graph",
      paper_bgcolor: "rgba(0,0,0,0)",
      plot_bgcolor: "#fffdf8",
      xaxis: { title: "Traffic Density" },
      yaxis: { title: "Average Speed" },
      margin: { t: 52, r: 16, b: 56, l: 56 },
    },
  };

  const clusterBarFigure = {
    data: [
      {
        type: "bar",
        x: data.clusters.map((c) => `Cluster ${c.cluster}`),
        y: data.clusters.map((c) => c.traffic_density),
        text: data.clusters.map((c) => c.traffic_density.toFixed(2)),
        textposition: "outside",
        marker: { color: ["#79E381", "#48C353", "#009CD1", "#63CFEA"] },
      },
    ],
    layout: {
      title: "Avg Traffic Density by Cluster",
      paper_bgcolor: "rgba(0,0,0,0)",
      plot_bgcolor: "#fffdf8",
      xaxis: { title: "Cluster" },
      yaxis: { title: "Traffic Density" },
      margin: { t: 52, r: 16, b: 56, l: 56 },
    },
  };

  await plot("chart-primary", clusterFigure);
  await plot("chart-secondary", clusterBarFigure);

  const avgDensity = data.clusters.length
    ? (data.clusters.reduce((sum, row) => sum + row.traffic_density, 0) / data.clusters.length).toFixed(2)
    : "0";
  const avgSpeed = data.clusters.length
    ? (data.clusters.reduce((sum, row) => sum + row.avg_speed, 0) / data.clusters.length).toFixed(2)
    : "0";
  const peakDensity = data.clusters.length
    ? Math.max(...data.clusters.map((c) => c.traffic_density)).toFixed(2)
    : "0";

  renderMetrics([
    { label: "Avg Traffic Density", value: avgDensity, note: "Mean traffic density across all clusters." },
    { label: "Avg Speed", value: `${avgSpeed} km/h`, note: "Mean vehicle speed across cluster centroids." },
    { label: "Peak Cluster Density", value: peakDensity, note: "Highest density recorded in any cluster." },
    { label: "Total Clusters", value: `${data.clusters.length}`, note: "Number of traffic behaviour groups identified." },
  ]);
}

async function loadEnergy() {
  const data = await fetchJSON("/energy");
  updatePanelText("energy");

  const consumptionFigure = {
    data: [
      {
        type: "bar",
        x: data.building_summary.map((item) => item["Building Type"]),
        y: data.building_summary.map((item) => item["Energy Consumption"]),
        marker: { color: ["#79E381", "#48C353", "#009CD1", "#63CFEA"] },
      },
    ],
    layout: {
      title: "Energy Consumption by Building Type",
      paper_bgcolor: "rgba(0,0,0,0)",
      plot_bgcolor: "#fffdf8",
      xaxis: { title: "Building Type" },
      yaxis: { title: "Energy Consumption" },
      margin: { t: 52, r: 16, b: 56, l: 56 },
    },
  };

  const demandFigure = {
    data: [
      {
        type: "bar",
        x: data.building_summary.map((item) => item["Building Type"]),
        y: data.building_summary.map((item) => item["predicted_energy_demand"]),
        text: data.building_summary.map((item) => item["predicted_energy_demand"].toFixed(2)),
        textposition: "outside",
        marker: { color: ["#79E381", "#48C353", "#009CD1", "#63CFEA"] },
      },
    ],
    layout: {
      title: "Predicted Energy Demand by Building Type",
      paper_bgcolor: "rgba(0,0,0,0)",
      plot_bgcolor: "#fffdf8",
      xaxis: { title: "Building Type" },
      yaxis: { title: "Predicted Energy Demand" },
      margin: { t: 52, r: 16, b: 56, l: 56 },
    },
  };

  await plot("chart-primary", consumptionFigure);
  await plot("chart-secondary", demandFigure);
  renderMetrics([
    { label: "Average Consumption", value: `${data.summary.average_consumption}`, note: "Baseline mean across all energy records." },
    { label: "Peak Demand", value: `${data.summary.predicted_peak_consumption}`, note: "Maximum predicted demand after scaling." },
    { label: "Building Types", value: `${data.building_summary.length}`, note: "Number of distinct building categories in dataset." },
    { label: "Top Consuming Type", value: data.building_summary.reduce((a, b) => a["Energy Consumption"] > b["Energy Consumption"] ? a : b)["Building Type"], note: "Building type with highest average energy use." },
  ]);
}

async function loadPopulation() {
  const data = await fetchJSON("/population");
  updatePanelText("population");

  const primaryFigure = {
    data: [
      {
        type: "scatter",
        mode: "lines+markers",
        x: data.historical.map((item) => item.year),
        y: data.historical.map((item) => item.population_estimate),
        name: "Population Estimate",
        line: { color: "#79E381", width: 3 },
      },
      {
        type: "scatter",
        mode: "lines+markers",
        x: data.forecast.map((item) => item.year),
        y: data.forecast.map((item) => item.predicted_population),
        name: "Forecast Population",
        line: { color: "#009CD1", width: 3, dash: "dash" },
      },
    ],
    layout: {
      title: "Population Growth Trend",
      paper_bgcolor: "rgba(0,0,0,0)",
      plot_bgcolor: "#fffdf8",
      xaxis: { title: "Year" },
      yaxis: { title: "Population Estimate" },
      margin: { t: 52, r: 16, b: 56, l: 56 },
    },
  };

  const forecastBarFigure = {
    data: [
      {
        type: "bar",
        x: data.forecast.map((item) => item.year),
        y: data.forecast.map((item) => item.predicted_population),
        text: data.forecast.map((item) => Math.round(item.predicted_population).toLocaleString()),
        textposition: "outside",
        marker: { color: ["#79E381", "#48C353", "#009CD1", "#63CFEA", "#79E381"] },
      },
    ],
    layout: {
      title: "5-Year Population Forecast",
      paper_bgcolor: "rgba(0,0,0,0)",
      plot_bgcolor: "#fffdf8",
      xaxis: { title: "Year" },
      yaxis: { title: "Predicted Population" },
      margin: { t: 52, r: 16, b: 56, l: 56 },
    },
  };

  await plot("chart-primary", primaryFigure);
  await plot("chart-secondary", forecastBarFigure);
  renderMetrics([
    { label: "Latest Estimate", value: `${Math.round(data.summary.latest_population).toLocaleString()}`, note: "Current modeled population estimate." },
    { label: "Growth Rate", value: `${data.summary.growth_rate_percent}%`, note: "Forecast growth across the next five years." },
    { label: "Forecast Population", value: `${Math.round(data.forecast[data.forecast.length - 1]?.predicted_population || 0).toLocaleString()}`, note: "Predicted population at end of 5-year horizon." },
    { label: "Historical Years", value: `${data.historical.length}`, note: "Number of years of historical data available." },
  ]);
}

async function loadAQI() {
  const data = await fetchJSON("/aqi");
  updatePanelText("aqi");

  const historyFigure = {
    data: [
      {
        type: "scatter",
        mode: "lines",
        x: data.historical.map((item) => item.Date),
        y: data.historical.map((item) => item.AQI),
        line: { color: "#48C353", width: 2 },
        name: "Historical AQI",
      },
      {
        type: "scatter",
        mode: "lines",
        x: data.forecast.map((item) => item.Date),
        y: data.forecast.map((item) => item.predicted_aqi),
        line: { color: "#63CFEA", width: 2, dash: "dot" },
        name: "Forecast AQI",
      },
    ],
    layout: {
      title: "AQI Trend",
      paper_bgcolor: "rgba(0,0,0,0)",
      plot_bgcolor: "#fffdf8",
      xaxis: { title: "Date" },
      yaxis: { title: "AQI" },
      margin: { t: 52, r: 16, b: 56, l: 56 },
    },
  };

  const aqiForecastBarFigure = {
    data: [
      {
        type: "bar",
        x: data.forecast.map((item) => item.Date),
        y: data.forecast.map((item) => item.predicted_aqi),
        marker: { color: "#63CFEA" },
        name: "Predicted AQI",
      },
    ],
    layout: {
      title: "30-Day AQI Forecast",
      paper_bgcolor: "rgba(0,0,0,0)",
      plot_bgcolor: "#fffdf8",
      xaxis: { title: "Date" },
      yaxis: { title: "Predicted AQI" },
      margin: { t: 52, r: 16, b: 56, l: 56 },
    },
  };

  await plot("chart-primary", historyFigure);
  await plot("chart-secondary", aqiForecastBarFigure);

  const forecastAqiValues = data.forecast.map((f) => f.predicted_aqi);
  const avgForecastAqi = forecastAqiValues.length
    ? (forecastAqiValues.reduce((s, v) => s + v, 0) / forecastAqiValues.length).toFixed(2)
    : "N/A";
  const maxForecastAqi = forecastAqiValues.length ? Math.max(...forecastAqiValues).toFixed(2) : "N/A";

  renderMetrics([
    { label: "Latest AQI", value: `${data.summary.latest_aqi}`, note: "Most recent historical AQI reading." },
    { label: "30-Day Outlook", value: `${data.summary.forecast_aqi}`, note: "Predicted AQI at the end of the forecast horizon." },
    { label: "Avg Forecast AQI", value: avgForecastAqi, note: "Mean predicted AQI over the 30-day forecast window." },
    { label: "Peak Forecast AQI", value: maxForecastAqi, note: "Highest predicted AQI during the forecast period." },
  ]);
}

async function loadRecommendations() {
  const data = await fetchJSON("/recommendations");
  updatePanelText("recommendations");
  document.getElementById("chart-primary").innerHTML = `
    <div class="empty-state">
      <h3>AI Recommendations Active</h3>
      <p>The recommendation engine combines rule-based thresholds with model summaries from traffic, AQI, energy, and population analytics.</p>
    </div>
  `;
  document.getElementById("chart-secondary").innerHTML = `
    <div class="empty-state">
      <h3>Action Focus</h3>
      <p>Use the insight feed to prioritize interventions, then validate patterns in the full Dash analytics workspace.</p>
    </div>
  `;
  renderMetrics([
    { label: "Recommendations", value: `${data.recommendations.length}`, note: "Current action items generated for the city." },
    { label: "Highest Priority", value: data.recommendations.some((item) => item.severity === "high") ? "High" : "Moderate", note: "Based on the present model outputs." },
    { label: "Domains Covered", value: `${new Set(data.recommendations.map((item) => item.category)).size}`, note: "Unique city domains represented in the guidance." },
    { label: "Decision Mode", value: "Rule + ML", note: "Combined deterministic thresholds and predictive context." },
  ]);
  renderInsights(data.recommendations);
}

async function loadView(view) {
  state.currentView = view;
  document.querySelectorAll(".nav-button").forEach((button) => {
    button.classList.toggle("active", button.dataset.view === view);
  });

  if (view !== "recommendations") {
    document.getElementById("chart-primary").innerHTML = "";
    document.getElementById("chart-secondary").innerHTML = "";
  }

  if (view === "traffic") {
    await loadTraffic();
  } else if (view === "energy") {
    await loadEnergy();
  } else if (view === "population") {
    await loadPopulation();
  } else if (view === "aqi") {
    await loadAQI();
  } else {
    await loadRecommendations();
  }

  if (view !== "recommendations") {
    const recommendations = await fetchJSON("/recommendations");
    renderInsights(recommendations.recommendations);
  }
}

document.querySelectorAll(".nav-button").forEach((button) => {
  button.addEventListener("click", () => loadView(button.dataset.view));
});

document.getElementById("download-chart").addEventListener("click", () => {
  if (!state.latestPrimaryFigure) {
    return;
  }
  const selectedFormat = document.getElementById("export-format").value;
  const format = selectedFormat === "jpg" ? "jpeg" : selectedFormat;
  Plotly.downloadImage(document.getElementById("chart-primary"), {
    format,
    filename: `greencity-${state.currentView}`,
    width: 1280,
    height: 720,
  });
});

loadView("traffic").catch((error) => {
  document.getElementById("chart-primary").innerHTML = `<p>${error.message}</p>`;
});
