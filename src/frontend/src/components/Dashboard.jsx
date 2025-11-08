import React, { useEffect, useState } from "react";
import "./styles/Dashboard.css";
import {
  LineChart,
  Line,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  BarChart,
  Bar,
  ResponsiveContainer,
  Legend,
  Area,
  AreaChart,
  PieChart,
  Pie,
  Cell,
} from "recharts";
import { TrendingUp, Users, Package, Globe, DollarSign, ShoppingCart } from "lucide-react";

// Mock EdaCards component
const EdaCard = ({ title, value, icon: Icon, color, trend }) => (
  <div className="eda-card" style={{ borderTopColor: color }}>
    <div className="eda-card-header">
      <div className="eda-card-icon" style={{ backgroundColor: `${color}20` }}>
        <Icon size={24} color={color} />
      </div>
      {trend && (
        <div className="eda-card-trend" style={{ color: trend > 0 ? '#10b981' : '#ef4444' }}>
          <TrendingUp size={16} />
          <span>{Math.abs(trend)}%</span>
        </div>
      )}
    </div>
    <div className="eda-card-content">
      <h3 className="eda-card-title">{title}</h3>
      <p className="eda-card-value">{value}</p>
    </div>
  </div>
);

// Custom Tooltip Component
const CustomTooltip = ({ active, payload, label }) => {
  if (active && payload && payload.length) {
    return (
      <div className="custom-tooltip">
        <p className="tooltip-label">{label}</p>
        {payload.map((entry, index) => (
          <p key={index} style={{ color: entry.color }}>
            {entry.name}: <strong>${entry.value.toLocaleString()}</strong>
          </p>
        ))}
      </div>
    );
  }
  return null;
};

function Dashboard() {
  const [summary, setSummary] = useState(null);
  const [loading, setLoading] = useState(true);
  const [activeChart, setActiveChart] = useState('revenue');

  // Mock data - replace with actual API call
  useEffect(() => {
    const fetchSummary = async () => {
      try {
        // Simulating API call with mock data
        const mockData = {
          summary: {
            total_revenue: 8472650,
            unique_customers: 4372,
            unique_products: 3877,
            countries: 38,
          },
          monthly_revenue: {
            months: ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'],
            revenue: [680000, 720000, 850000, 790000, 920000, 880000, 950000, 1020000, 890000, 960000, 1050000, 1100000],
          },
          top_products: [
            { description: 'Wireless Headphones', total: 125000 },
            { description: 'Smart Watch Pro', total: 98000 },
            { description: 'Laptop Stand', total: 87000 },
            { description: 'USB-C Hub', total: 76000 },
            { description: 'Mechanical Keyboard', total: 65000 },
          ],
          top_countries: [
            { country: 'United States', total: 2850000 },
            { country: 'United Kingdom', total: 1920000 },
            { country: 'Germany', total: 1450000 },
            { country: 'France', total: 980000 },
            { country: 'Canada', total: 750000 },
          ],
        };
        
        setTimeout(() => {
          setSummary(mockData);
          setLoading(false);
        }, 1000);
      } catch (error) {
        console.error("Error fetching summary:", error);
        setLoading(false);
      }
    };
    fetchSummary();
  }, []);

  if (loading) {
    return (
      <div className="dashboard-loading">
        <div className="loader"></div>
        <p>Loading your insights...</p>
      </div>
    );
  }

  if (!summary) {
    return (
      <div className="dashboard-error">
        <ShoppingCart size={64} />
        <h2>No data available</h2>
        <p>Please check your connection and try again</p>
      </div>
    );
  }

  const { summary: stats, monthly_revenue, top_products, top_countries } = summary;

  const revenueData = monthly_revenue.months.map((m, i) => ({
    month: m,
    revenue: monthly_revenue.revenue[i],
  }));

  const COLORS = ['#6366f1', '#8b5cf6', '#ec4899', '#f59e0b', '#10b981'];

  return (
    <div className="dashboard-container">
      {/* Header */}
      <div className="dashboard-header">
        <div>
          <h1 className="dashboard-title">E-Commerce Analytics</h1>
          <p className="dashboard-subtitle">Real-time insights into your business performance</p>
        </div>
        <div className="dashboard-date">
          <span>Last updated: {new Date().toLocaleDateString()}</span>
        </div>
      </div>

      {/* Summary Cards */}
      <div className="eda-cards-wrapper">
        <EdaCard 
          title="Total Revenue" 
          value={`$${stats.total_revenue.toLocaleString()}`}
          icon={DollarSign}
          color="#6366f1"
          trend={12.5}
        />
        <EdaCard 
          title="Unique Customers" 
          value={stats.unique_customers.toLocaleString()}
          icon={Users}
          color="#8b5cf6"
          trend={8.2}
        />
        <EdaCard 
          title="Unique Products" 
          value={stats.unique_products.toLocaleString()}
          icon={Package}
          color="#ec4899"
          trend={-2.4}
        />
        <EdaCard 
          title="Countries Served" 
          value={stats.countries}
          icon={Globe}
          color="#10b981"
          trend={5.1}
        />
      </div>

      {/* Monthly Revenue Trend */}
      <div className="chart-section chart-highlight">
        <div className="chart-header">
          <div>
            <h2 className="chart-title">📈 Revenue Trends</h2>
            <p className="chart-subtitle">Monthly performance overview</p>
          </div>
          <div className="chart-tabs">
            <button 
              className={`chart-tab ${activeChart === 'revenue' ? 'active' : ''}`}
              onClick={() => setActiveChart('revenue')}
            >
              Line Chart
            </button>
            <button 
              className={`chart-tab ${activeChart === 'area' ? 'active' : ''}`}
              onClick={() => setActiveChart('area')}
            >
              Area Chart
            </button>
          </div>
        </div>
        <ResponsiveContainer width="100%" height={350}>
          {activeChart === 'revenue' ? (
            <LineChart data={revenueData}>
              <defs>
                <linearGradient id="colorRevenue" x1="0" y1="0" x2="0" y2="1">
                  <stop offset="5%" stopColor="#6366f1" stopOpacity={0.8}/>
                  <stop offset="95%" stopColor="#6366f1" stopOpacity={0.1}/>
                </linearGradient>
              </defs>
              <CartesianGrid strokeDasharray="3 3" stroke="#e5e7eb" />
              <XAxis 
                dataKey="month" 
                stroke="#6b7280"
                style={{ fontSize: '12px' }}
              />
              <YAxis 
                stroke="#6b7280"
                style={{ fontSize: '12px' }}
                tickFormatter={(value) => `$${(value / 1000).toFixed(0)}k`}
              />
              <Tooltip content={<CustomTooltip />} />
              <Legend />
              <Line 
                type="monotone" 
                dataKey="revenue" 
                stroke="#6366f1" 
                strokeWidth={3}
                dot={{ fill: '#6366f1', strokeWidth: 2, r: 4 }}
                activeDot={{ r: 6 }}
                name="Revenue"
              />
            </LineChart>
          ) : (
            <AreaChart data={revenueData}>
              <defs>
                <linearGradient id="colorArea" x1="0" y1="0" x2="0" y2="1">
                  <stop offset="5%" stopColor="#8b5cf6" stopOpacity={0.8}/>
                  <stop offset="95%" stopColor="#8b5cf6" stopOpacity={0.1}/>
                </linearGradient>
              </defs>
              <CartesianGrid strokeDasharray="3 3" stroke="#e5e7eb" />
              <XAxis 
                dataKey="month" 
                stroke="#6b7280"
                style={{ fontSize: '12px' }}
              />
              <YAxis 
                stroke="#6b7280"
                style={{ fontSize: '12px' }}
                tickFormatter={(value) => `$${(value / 1000).toFixed(0)}k`}
              />
              <Tooltip content={<CustomTooltip />} />
              <Legend />
              <Area 
                type="monotone" 
                dataKey="revenue" 
                stroke="#8b5cf6" 
                fillOpacity={1}
                fill="url(#colorArea)"
                name="Revenue"
              />
            </AreaChart>
          )}
        </ResponsiveContainer>
      </div>

      {/* Two Column Layout */}
      <div className="charts-grid">
        {/* Top Products */}
        <div className="chart-section">
          <div className="chart-header">
            <div>
              <h2 className="chart-title">🏆 Top Products</h2>
              <p className="chart-subtitle">Best sellers by revenue</p>
            </div>
          </div>
          <ResponsiveContainer width="100%" height={320}>
            <BarChart data={top_products} layout="vertical">
              <CartesianGrid strokeDasharray="3 3" stroke="#e5e7eb" />
              <XAxis 
                type="number"
                stroke="#6b7280"
                style={{ fontSize: '12px' }}
                tickFormatter={(value) => `$${(value / 1000).toFixed(0)}k`}
              />
              <YAxis 
                type="category"
                dataKey="description" 
                width={150}
                stroke="#6b7280"
                style={{ fontSize: '11px' }}
              />
              <Tooltip content={<CustomTooltip />} />
              <Bar dataKey="total" radius={[0, 8, 8, 0]} name="Revenue">
                {top_products.map((entry, index) => (
                  <Cell key={`cell-${index}`} fill={COLORS[index % COLORS.length]} />
                ))}
              </Bar>
            </BarChart>
          </ResponsiveContainer>
        </div>

        {/* Top Countries */}
        <div className="chart-section">
          <div className="chart-header">
            <div>
              <h2 className="chart-title">🌍 Geographic Distribution</h2>
              <p className="chart-subtitle">Revenue by country</p>
            </div>
          </div>
          <ResponsiveContainer width="100%" height={320}>
            <PieChart>
              <Pie
                data={top_countries}
                cx="50%"
                cy="50%"
                labelLine={false}
                label={({ country, percent }) => `${country} ${(percent * 100).toFixed(0)}%`}
                outerRadius={100}
                fill="#8884d8"
                dataKey="total"
              >
                {top_countries.map((entry, index) => (
                  <Cell key={`cell-${index}`} fill={COLORS[index % COLORS.length]} />
                ))}
              </Pie>
              <Tooltip content={<CustomTooltip />} />
            </PieChart>
          </ResponsiveContainer>
        </div>
      </div>
    </div>
  );
}

export default Dashboard;