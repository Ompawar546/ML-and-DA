import React from "react";
import { BrowserRouter as Router, Routes, Route } from "react-router-dom";
import Navbar from "./components/Navbar";
import Dashboard from "./components/Dashboard";
import SalesChart from "./components/SalesChart";
import ClusterTrend from "./components/ClusterTrend";
import RecommendForm from "./components/RecommendForm";

function App() {
  return (
    <Router>
      <Navbar />
      <div style={{ padding: "0 20px", marginTop: "20px" }}>
        <Routes>
          <Route path="/" element={<Dashboard />} />
          <Route path="/forecast" element={<SalesChart />} />
          <Route path="/clusters" element={<ClusterTrend />} />
          <Route path="/recommend" element={<RecommendForm />} />
        </Routes>
      </div>
    </Router>
  );
}

export default App;
