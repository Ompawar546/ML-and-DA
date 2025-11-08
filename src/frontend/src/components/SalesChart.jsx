import React, { useEffect, useState } from "react";
import "./styles/SalesChart.css";
import {
  LineChart,
  Line,
  XAxis,
  YAxis,
  Tooltip,
  ResponsiveContainer,
  CartesianGrid,
  Area,
  AreaChart,
  Legend,
  ReferenceLine,
} from "recharts";
import { TrendingUp, Calendar, Activity, Info } from "lucide-react";

// Custom Tooltip
const CustomTooltip = ({ active, payload, label }) => {
  if (active && payload && payload.length) {
    return (
      <div className="forecast-tooltip">
        <p className="tooltip-month">{label}</p>
        <div className="tooltip-content">
          <div className="tooltip-row predicted">
            <span className="tooltip-label">Predicted:</span>
            <span className="tooltip-value">${payload[0]?.value?.toLocaleString()}</span>
          </div>
          {payload[1] && (
            <div className="tooltip-row upper">
              <span className="tooltip-label">Upper Bound:</span>
              <span className="tooltip-value">${payload[1]?.value?.toLocaleString()}</span>
            </div>
          )}
          {payload[2] && (
            <div className="tooltip-row lower">
              <span className="tooltip-label">Lower Bound:</span>
              <span className="tooltip-value">${payload[2]?.value?.toLocaleString()}</span>
            </div>
          )}
        </div>
      </div>
    );
  }
  return null;
};

const SalesChart = () => {
  const [data, setData] = useState([]);
  const [loading, setLoading] = useState(true);
  const [chartType, setChartType] = useState('line'); // 'line' or 'area'
  const [showConfidence, setShowConfidence] = useState(true);

  useEffect(() => {
    async function fetchForecast() {
      try {
        // Mock data - replace with actual API call
        const mockData = {
          months: ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'],
          predicted: [650000, 720000, 680000, 790000, 850000, 820000, 920000, 880000, 950000, 1020000, 980000, 1100000],
          lower: [580000, 640000, 600000, 700000, 760000, 730000, 820000, 780000, 850000, 910000, 870000, 980000],
          upper: [720000, 800000, 760000, 880000, 940000, 910000, 1020000, 980000, 1050000, 1130000, 1090000, 1220000],
        };

        setTimeout(() => {
          if (mockData && mockData.months) {
            const formatted = mockData.months.map((month, i) => ({
              month,
              predicted: mockData.predicted[i],
              lower: mockData.lower[i],
              upper: mockData.upper[i],
            }));
            setData(formatted);
          }
          setLoading(false);
        }, 800);
      } catch (error) {
        console.error("Error fetching forecast:", error);
        setLoading(false);
      }
    }
    fetchForecast();
  }, []);

  // Calculate statistics
  const avgPredicted = data.length > 0 
    ? (data.reduce((sum, item) => sum + item.predicted, 0) / data.length).toFixed(0)
    : 0;
  
  const maxPredicted = data.length > 0
    ? Math.max(...data.map(item => item.predicted))
    : 0;

  const minPredicted = data.length > 0
    ? Math.min(...data.map(item => item.predicted))
    : 0;

  return (
    <div className="sales-chart-wrapper">
      <div className="sales-chart-container">
        {/* Header Section */}
        <div className="chart-header-section">
          <div className="header-left">
            <div className="header-icon">
              <TrendingUp size={32} />
            </div>
            <div className="header-text">
              <h3 className="chart-main-title">Sales Forecast Analytics</h3>
              <p className="chart-subtitle">
                <Calendar size={14} />
                Predicted monthly sales with confidence intervals
              </p>
            </div>
          </div>
          
          <div className="header-controls">
            <div className="control-group">
              <button
                className={`control-btn ${chartType === 'line' ? 'active' : ''}`}
                onClick={() => setChartType('line')}
              >
                Line View
              </button>
              <button
                className={`control-btn ${chartType === 'area' ? 'active' : ''}`}
                onClick={() => setChartType('area')}
              >
                Area View
              </button>
            </div>
            <button
              className={`toggle-confidence ${showConfidence ? 'active' : ''}`}
              onClick={() => setShowConfidence(!showConfidence)}
            >
              <Activity size={16} />
              {showConfidence ? 'Hide' : 'Show'} Confidence
            </button>
          </div>
        </div>

        {/* Stats Cards */}
        {!loading && data.length > 0 && (
          <div className="stats-row">
            <div className="stat-card">
              <div className="stat-icon avg">📊</div>
              <div className="stat-content">
                <span className="stat-label">Average</span>
                <span className="stat-value">${parseInt(avgPredicted).toLocaleString()}</span>
              </div>
            </div>
            <div className="stat-card">
              <div className="stat-icon max">📈</div>
              <div className="stat-content">
                <span className="stat-label">Peak Month</span>
                <span className="stat-value">${maxPredicted.toLocaleString()}</span>
              </div>
            </div>
            <div className="stat-card">
              <div className="stat-icon min">📉</div>
              <div className="stat-content">
                <span className="stat-label">Lowest Month</span>
                <span className="stat-value">${minPredicted.toLocaleString()}</span>
              </div>
            </div>
          </div>
        )}

        {/* Chart Section */}
        <div className="chart-content">
          {loading ? (
            <div className="loading-state">
              <div className="loading-spinner"></div>
              <p className="loading-text">Analyzing forecast data...</p>
            </div>
          ) : data.length === 0 ? (
            <div className="empty-state">
              <Info size={48} />
              <p>No forecast data available</p>
            </div>
          ) : (
            <>
              <div className="chart-info-banner">
                <Info size={16} />
                <span>Forecast model confidence range shown in shaded area</span>
              </div>
              
              <ResponsiveContainer width="100%" height={450}>
                {chartType === 'line' ? (
                  <LineChart data={data} margin={{ top: 20, right: 30, left: 20, bottom: 20 }}>
                    <defs>
                      <linearGradient id="confidenceGradient" x1="0" y1="0" x2="0" y2="1">
                        <stop offset="5%" stopColor="#f39c12" stopOpacity={0.3}/>
                        <stop offset="95%" stopColor="#f39c12" stopOpacity={0.05}/>
                      </linearGradient>
                    </defs>
                    <CartesianGrid strokeDasharray="3 3" stroke="#e5e7eb" />
                    <XAxis 
                      dataKey="month" 
                      stroke="#6b7280"
                      style={{ fontSize: '13px', fontWeight: '500' }}
                    />
                    <YAxis 
                      stroke="#6b7280"
                      style={{ fontSize: '13px' }}
                      tickFormatter={(value) => `$${(value / 1000).toFixed(0)}k`}
                    />
                    <Tooltip content={<CustomTooltip />} />
                    <Legend 
                      wrapperStyle={{ paddingTop: '20px' }}
                      iconType="line"
                    />

                    {/* Confidence Range */}
                    {showConfidence && (
                      <>
                        <Area
                          type="monotone"
                          dataKey="upper"
                          stroke="none"
                          fill="url(#confidenceGradient)"
                          fillOpacity={1}
                          name="Upper Bound"
                        />
                        <Area
                          type="monotone"
                          dataKey="lower"
                          stroke="none"
                          fill="url(#confidenceGradient)"
                          fillOpacity={1}
                          name="Lower Bound"
                        />
                      </>
                    )}

                    {/* Predicted Line */}
                    <Line
                      type="monotone"
                      dataKey="predicted"
                      stroke="#f39c12"
                      strokeWidth={3}
                      dot={{ fill: '#f39c12', strokeWidth: 2, r: 5 }}
                      activeDot={{ r: 7, stroke: '#fff', strokeWidth: 2 }}
                      name="Predicted Sales"
                    />
                  </LineChart>
                ) : (
                  <AreaChart data={data} margin={{ top: 20, right: 30, left: 20, bottom: 20 }}>
                    <defs>
                      <linearGradient id="areaGradient" x1="0" y1="0" x2="0" y2="1">
                        <stop offset="5%" stopColor="#f39c12" stopOpacity={0.8}/>
                        <stop offset="95%" stopColor="#f39c12" stopOpacity={0.1}/>
                      </linearGradient>
                      <linearGradient id="upperGradient" x1="0" y1="0" x2="0" y2="1">
                        <stop offset="5%" stopColor="#e67e22" stopOpacity={0.4}/>
                        <stop offset="95%" stopColor="#e67e22" stopOpacity={0.05}/>
                      </linearGradient>
                      <linearGradient id="lowerGradient" x1="0" y1="0" x2="0" y2="1">
                        <stop offset="5%" stopColor="#f39c12" stopOpacity={0.2}/>
                        <stop offset="95%" stopColor="#f39c12" stopOpacity={0.02}/>
                      </linearGradient>
                    </defs>
                    <CartesianGrid strokeDasharray="3 3" stroke="#e5e7eb" />
                    <XAxis 
                      dataKey="month" 
                      stroke="#6b7280"
                      style={{ fontSize: '13px', fontWeight: '500' }}
                    />
                    <YAxis 
                      stroke="#6b7280"
                      style={{ fontSize: '13px' }}
                      tickFormatter={(value) => `$${(value / 1000).toFixed(0)}k`}
                    />
                    <Tooltip content={<CustomTooltip />} />
                    <Legend 
                      wrapperStyle={{ paddingTop: '20px' }}
                    />

                    {showConfidence && (
                      <>
                        <Area
                          type="monotone"
                          dataKey="upper"
                          stroke="#e67e22"
                          strokeWidth={1}
                          fill="url(#upperGradient)"
                          name="Upper Bound"
                        />
                        <Area
                          type="monotone"
                          dataKey="lower"
                          stroke="#d68910"
                          strokeWidth={1}
                          fill="url(#lowerGradient)"
                          name="Lower Bound"
                        />
                      </>
                    )}

                    <Area
                      type="monotone"
                      dataKey="predicted"
                      stroke="#f39c12"
                      strokeWidth={3}
                      fill="url(#areaGradient)"
                      name="Predicted Sales"
                    />
                  </AreaChart>
                )}
              </ResponsiveContainer>

              {/* Legend Info */}
              <div className="chart-legend-info">
                <div className="legend-item">
                  <div className="legend-color predicted"></div>
                  <span>Predicted sales based on historical data and trends</span>
                </div>
                <div className="legend-item">
                  <div className="legend-color confidence"></div>
                  <span>95% confidence interval showing potential variance</span>
                </div>
              </div>
            </>
          )}
        </div>
      </div>
    </div>
  );
};

export default SalesChart;