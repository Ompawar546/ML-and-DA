import os
import pandas as pd
import matplotlib.pyplot as plt
from prophet import Prophet
from sqlalchemy import create_engine
from dotenv import load_dotenv

# ==============================
# 1️⃣ Load environment & connect DB
# ==============================
load_dotenv()
DATABASE_URL = os.getenv("DATABASE_URL")

if not DATABASE_URL:
    raise SystemExit("❌ DATABASE_URL not found in .env file")

engine = create_engine(DATABASE_URL)

print("🚀 Fetching data from PostgreSQL...")

# ==============================
# 2️⃣ Load and prepare data
# ==============================
invoices = pd.read_sql("SELECT * FROM invoices;", engine)
invoices["invoicedate"] = pd.to_datetime(invoices["invoicedate"])
invoices["total"] = invoices["quantity"] * invoices["price"]

# Group monthly revenue
monthly_data = (
    invoices.groupby(invoices["invoicedate"].dt.to_period("M"))["total"]
    .sum()
    .reset_index()
)
monthly_data["month"] = monthly_data["invoicedate"].dt.to_timestamp()

print("✅ Monthly data prepared:")
print(monthly_data.head())

# ==============================
# 3️⃣ Prepare for Prophet
# ==============================
df_prophet = monthly_data.rename(columns={"month": "ds", "total": "y"})

# Initialize Prophet model
model = Prophet(yearly_seasonality=True, weekly_seasonality=False, daily_seasonality=False)
model.fit(df_prophet)

# ==============================
# 4️⃣ Forecast next 3 months
# ==============================
future = model.make_future_dataframe(periods=3, freq="M")
forecast = model.predict(future)

print("✅ Forecast complete! Next 3 months added.")

# ==============================
# 5️⃣ Visualization
# ==============================
# Split into actual and forecasted
actual = forecast[forecast["ds"] <= df_prophet["ds"].max()]
future_pred = forecast[forecast["ds"] > df_prophet["ds"].max()]

plt.figure(figsize=(10, 6))

# Plot actual data
plt.plot(actual["ds"], actual["yhat"], label="Actual Revenue", color="blue", marker="o")

# Plot forecasted data
plt.plot(future_pred["ds"], future_pred["yhat"], label="Forecasted Revenue (Next 3 Months)", color="orange", linestyle="--", marker="x")

# Add uncertainty range (confidence interval)
plt.fill_between(
    forecast["ds"],
    forecast["yhat_lower"],
    forecast["yhat_upper"],
    color="orange",
    alpha=0.2,
    label="Confidence Interval"
)

# Mark forecast start
plt.axvline(x=df_prophet["ds"].max(), color="red", linestyle=":", label="Forecast Start")

# Labels and title
plt.title("📈 Prophet Sales Forecast — Actual vs Predicted")
plt.xlabel("Month")
plt.ylabel("Revenue (£)")
plt.legend()
plt.tight_layout()
plt.show()

print("\n✅ Prophet forecasting visualization completed successfully.")
