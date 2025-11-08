import React, { useEffect, useState } from "react";
import { getClusterTrends } from "../utils/api";
import {
  Chart as ChartJS,
  CategoryScale,
  LinearScale,
  PointElement,
  LineElement,
  BarElement,
  Title,
  Tooltip,
  Legend,
} from "chart.js";
import { Line, Bar } from "react-chartjs-2";
import "./styles/ClusterTrends.css";

ChartJS.register(
  CategoryScale,
  LinearScale,
  PointElement,
  LineElement,
  BarElement,
  Title,
  Tooltip,
  Legend
);

function ClusterTrends() {
  const [clusterData, setClusterData] = useState(null);
  const [chartType, setChartType] = useState("auto");
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    async function fetchData() {
      try {
        const data = await getClusterTrends();

        if (!data) {
          setError("No data received from server.");
          setLoading(false);
          return;
        }

        // --- Detect which kind of data we received ---
        if (!Array.isArray(data) && data["Cluster 0"]) {
          // time-series structure
          setChartType("trend");
        } else if (Array.isArray(data) && data[0]?.num_products) {
          // summary structure
          setChartType("summary");
        } else {
          setError("Unrecognized data format from API.");
        }

        setClusterData(data);
      } catch (err) {
        console.error(err);
        setError("Error fetching cluster data.");
      } finally {
        setLoading(false);
      }
    }

    fetchData();
  }, []);

  if (loading) {
    return (
      <div className="cluster-trends-container">
        <div className="cluster-loading">
          <div className="loading-spinner"></div>
          <p>Loading cluster insights...</p>
        </div>
      </div>
    );
  }

  if (error) {
    return (
      <div className="cluster-trends-container">
        <div className="cluster-error">
          <div className="error-icon">⚠️</div>
          <p>{error}</p>
        </div>
      </div>
    );
  }

  if (!clusterData) {
    return (
      <div className="cluster-trends-container">
        <div className="cluster-empty">
          <div className="empty-icon">📊</div>
          <p>No cluster data available</p>
        </div>
      </div>
    );
  }

  // --- Chart option A: Time-series trend (old style) ---
  if (chartType === "trend") {
    const labels = clusterData[Object.keys(clusterData)[0]].months;

    const colorPalette = [
      { border: "#6366f1", bg: "rgba(99, 102, 241, 0.1)" },
      { border: "#ec4899", bg: "rgba(236, 72, 153, 0.1)" },
      { border: "#10b981", bg: "rgba(16, 185, 129, 0.1)" },
      { border: "#f59e0b", bg: "rgba(245, 158, 11, 0.1)" },
      { border: "#8b5cf6", bg: "rgba(139, 92, 246, 0.1)" },
      { border: "#14b8a6", bg: "rgba(20, 184, 166, 0.1)" },
    ];

    const datasets = Object.keys(clusterData).map((cluster, i) => ({
      label: cluster,
      data: clusterData[cluster].normalized_revenue,
      borderColor: colorPalette[i % colorPalette.length].border,
      backgroundColor: colorPalette[i % colorPalette.length].bg,
      tension: 0.4,
      pointRadius: 4,
      pointHoverRadius: 6,
      borderWidth: 3,
      fill: true,
    }));

    const chartData = { labels, datasets };

    const options = {
      responsive: true,
      maintainAspectRatio: false,
      interaction: {
        mode: "index",
        intersect: false,
      },
      plugins: {
        legend: {
          position: "bottom",
          labels: {
            padding: 20,
            font: { size: 13, weight: "500" },
            usePointStyle: true,
            pointStyle: "circle",
          },
        },
        title: {
          display: true,
          text: "Cluster Revenue Trends (Normalized)",
          font: { size: 18, weight: "600" },
          padding: { top: 10, bottom: 30 },
          color: "#1f2937",
        },
        tooltip: {
          backgroundColor: "rgba(255, 255, 255, 0.95)",
          titleColor: "#1f2937",
          bodyColor: "#4b5563",
          borderColor: "#e5e7eb",
          borderWidth: 1,
          padding: 12,
          boxPadding: 6,
          usePointStyle: true,
          titleFont: { size: 14, weight: "600" },
          bodyFont: { size: 13 },
        },
      },
      scales: {
        x: {
          title: { display: true, text: "Month", font: { size: 14, weight: "600" }, color: "#374151" },
          grid: { display: false },
          ticks: { font: { size: 12 }, color: "#6b7280" },
        },
        y: {
          title: { display: true, text: "Normalized Revenue", font: { size: 14, weight: "600" }, color: "#374151" },
          beginAtZero: true,
          grid: { color: "#f3f4f6", drawBorder: false },
          ticks: { font: { size: 12 }, color: "#6b7280" },
        },
      },
    };

    return (
      <div className="cluster-trends-container">
        <div className="header-section">
          <h2 className="cluster-trends-title">
            <span className="title-icon">📈</span>
            Cluster Trends Analysis
          </h2>
          <p className="cluster-subtitle">Track revenue performance across different product clusters</p>
        </div>
        <div className="cluster-chart-wrapper">
          <Line data={chartData} options={options} />
        </div>
      </div>
    );
  }

  // --- Chart option B: Summary (keywords + num_products) ---
  if (chartType === "summary") {
    const labels = clusterData.map((d) => `Cluster ${d.cluster}`);
    const counts = clusterData.map((d) => d.num_products);
    
    const gradientColors = [
      "rgba(99, 102, 241, 0.8)",
      "rgba(236, 72, 153, 0.8)",
      "rgba(16, 185, 129, 0.8)",
      "rgba(245, 158, 11, 0.8)",
      "rgba(139, 92, 246, 0.8)",
      "rgba(20, 184, 166, 0.8)",
    ];

    const chartData = {
      labels,
      datasets: [
        {
          label: "Number of Products",
          data: counts,
          backgroundColor: counts.map((_, i) => gradientColors[i % gradientColors.length]),
          borderColor: counts.map((_, i) => gradientColors[i % gradientColors.length].replace("0.8", "1")),
          borderWidth: 2,
          borderRadius: 8,
          hoverBackgroundColor: counts.map((_, i) => gradientColors[i % gradientColors.length].replace("0.8", "0.9")),
        },
      ],
    };

    const options = {
      responsive: true,
      maintainAspectRatio: false,
      plugins: {
        legend: {
          position: "top",
          labels: {
            padding: 20,
            font: { size: 13, weight: "500" },
          },
        },
        title: {
          display: true,
          text: "Cluster Distribution Overview",
          font: { size: 18, weight: "600" },
          padding: { top: 10, bottom: 30 },
          color: "#1f2937",
        },
        tooltip: {
          backgroundColor: "rgba(255, 255, 255, 0.95)",
          titleColor: "#1f2937",
          bodyColor: "#4b5563",
          borderColor: "#e5e7eb",
          borderWidth: 1,
          padding: 12,
          boxPadding: 6,
          titleFont: { size: 14, weight: "600" },
          bodyFont: { size: 13 },
          callbacks: {
            afterLabel: (context) => {
              const keywords = clusterData[context.dataIndex].keywords;
              return `\nKeywords: ${keywords}`;
            },
          },
        },
      },
      scales: {
        x: {
          title: { display: true, text: "Cluster ID", font: { size: 14, weight: "600" }, color: "#374151" },
          grid: { display: false },
          ticks: { font: { size: 12 }, color: "#6b7280" },
        },
        y: {
          title: { display: true, text: "Number of Products", font: { size: 14, weight: "600" }, color: "#374151" },
          beginAtZero: true,
          grid: { color: "#f3f4f6", drawBorder: false },
          ticks: { font: { size: 12 }, color: "#6b7280" },
        },
      },
    };

    return (
      <div className="cluster-trends-container">
        <div className="header-section">
          <h2 className="cluster-trends-title">
            <span className="title-icon">🎯</span>
            Cluster Summary
          </h2>
          <p className="cluster-subtitle">Product distribution and key themes across clusters</p>
        </div>
        <div className="cluster-chart-wrapper">
          <Bar data={chartData} options={options} />
        </div>
        <div className="cluster-keywords-section">
          {clusterData.map((cluster, i) => (
            <div key={i} className="keyword-card" style={{ borderLeftColor: gradientColors[i % gradientColors.length] }}>
              <div className="keyword-header">Cluster {cluster.cluster}</div>
              <div className="keyword-count">{cluster.num_products} products</div>
              <div className="keyword-tags">
                {cluster.keywords.split(", ").map((keyword, j) => (
                  <span key={j} className="keyword-tag">{keyword}</span>
                ))}
              </div>
            </div>
          ))}
        </div>
      </div>
    );
  }

  return (
    <div className="cluster-trends-container">
      <div className="cluster-empty">
        <div className="empty-icon">📊</div>
        <p>No valid cluster data to display</p>
      </div>
    </div>
  );
}

export default ClusterTrends;