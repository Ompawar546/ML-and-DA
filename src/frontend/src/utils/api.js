import axios from "axios";

const BASE_URL = "http://127.0.0.1:5000/api";

// ======================================
// Summary (Dashboard)
// ======================================
export const getSummary = async () => {
  try {
    const res = await axios.get(`${BASE_URL}/summary`);
    return res.data;
  } catch (err) {
    console.error("Error fetching summary:", err);
    return null;
  }
};

// ======================================
// Recommendations
// ======================================
export const getRecommendations = async (customerId) => {
  try {
    const response = await fetch(`http://127.0.0.1:5000/api/recommend?customer_id=${customerId}`);
    const data = await response.json();
    return data;
  } catch (error) {
    console.error("Error fetching recommendations:", error);
    return { recommendations: [] };
  }
};


// ======================================
// Sales Forecast (Predicted only)
// ======================================
export const getSalesForecast = async () => {
  try {
    const res = await axios.get(`${BASE_URL}/sales-forecast`);
    return res.data; // { months, predicted, lower, upper }
  } catch (err) {
    console.error("Error fetching sales forecast:", err);
    return { months: [], predicted: [], lower: [], upper: [] };
  }
};

// ======================================
// Cluster Trends
// ======================================
export const getClusterTrends = async () => {
  try {
    const res = await axios.get(`${BASE_URL}/cluster-trends`);
    return res.data; // { "Cluster 0": {...}, "Cluster 1": {...}, ... }
  } catch (err) {
    console.error("Error fetching cluster trends:", err);
    return null;
  }
};

// ======================================
// Cluster Summary
// ======================================
export const getClusterSummary = async () => {
  try {
    const res = await axios.get(`${BASE_URL}/cluster-summary`);
    return res.data; // { total_clusters, cluster_summary: [...] }
  } catch (err) {
    console.error("Error fetching cluster summary:", err);
    return null;
  }
};

// ======================================
// Alternative fetch-style (optional)
// ======================================
export async function getForecast() {
  try {
    const response = await fetch(`${BASE_URL}/sales-forecast`);
    const data = await response.json();
    return data; // { months, predicted, lower, upper }
  } catch (error) {
    console.error("Error fetching forecast:", error);
    return { months: [], predicted: [], lower: [], upper: [] };
  }
}
