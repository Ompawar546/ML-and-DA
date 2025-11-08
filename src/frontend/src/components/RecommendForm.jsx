import React, { useState } from "react";
import { getRecommendations } from "../utils/api";
import "./styles/RecommendForm.css";

function Recommend() {
  const [customerId, setCustomerId] = useState("");
  const [recommendations, setRecommendations] = useState([]);
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  const handleFetch = async () => {
    if (!customerId) {
      setError("Please enter a customer ID");
      return;
    }

    setError("");
    setLoading(true);
    try {
      const data = await getRecommendations(customerId);
      if (data.error) {
        setError(data.error);
      } else {
        setRecommendations(data.recommendations || []);
      }
    } catch {
      setError("Error fetching recommendations");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="recommend-page">
      <h2>Product Recommendations</h2>
      <div className="recommend-form">
        <input
          type="number"
          placeholder="Enter Customer ID"
          value={customerId}
          onChange={(e) => setCustomerId(e.target.value)}
        />
        <button onClick={handleFetch}>Get Recommendations</button>
      </div>

      {loading && <p>Loading...</p>}
      {error && <p className="error">{error}</p>}

      {!loading && recommendations.length > 0 && (
        <div className="recommend-list">
          {recommendations.map((item, i) => (
            <div key={i} className="recommend-item">
              <p><b>{item.description}</b></p>
              <small>Stockcode: {item.stockcode}</small>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}

export default Recommend;
