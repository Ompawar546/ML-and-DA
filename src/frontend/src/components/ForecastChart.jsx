import React, { useEffect, useState } from "react";
import { getSalesForecast } from "../utils/api";

function ForecastChart() {
  const [forecast, setForecast] = useState(null);
  const [error, setError] = useState("");

  useEffect(() => {
    getSalesForecast()
      .then((data) => {
        if (data && Array.isArray(data.months)) {
          setForecast(data);
        } else {
          setError("Invalid forecast data format");
        }
      })
      .catch((err) => {
        console.error(err);
        setError("Failed to load forecast data");
      });
  }, []);

  if (error) {
    return <p style={{ color: "red" }}>{error}</p>;
  }

  if (!forecast) {
    return <p>Loading forecast...</p>;
  }

  // Safety checks
  const months = Array.isArray(forecast.months) ? forecast.months : [];
  const actual = Array.isArray(forecast.actual) ? forecast.actual : [];
  const predicted = Array.isArray(forecast.predicted) ? forecast.predicted : [];

  return (
    <div className="chart-card">
      <h3>📈 Sales Forecast (Monthly)</h3>
      <p>Note: showing actual vs predicted revenue for next months</p>

      <div className="forecast-table">
        {months.map((m, i) => (
          <div key={i} className="forecast-row">
            <span><strong>{m}</strong></span>
            <span>Actual: {actual[i] || "–"}</span>
            <span>Predicted: {predicted[i]?.toFixed(2) || "–"}</span>
          </div>
        ))}
      </div>
    </div>
  );
}

export default ForecastChart;
