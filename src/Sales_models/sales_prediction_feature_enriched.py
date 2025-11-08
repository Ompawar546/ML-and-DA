import os
import pandas as pd
import numpy as np
from sqlalchemy import create_engine
from dotenv import load_dotenv
from sklearn.model_selection import train_test_split
from sklearn.ensemble import GradientBoostingRegressor
from sklearn.metrics import mean_absolute_error, r2_score
import matplotlib.pyplot as plt

# =========================
# 1️⃣ Load Database & Data
# =========================
load_dotenv()
DATABASE_URL = os.getenv("DATABASE_URL")
engine = create_engine(DATABASE_URL)

print("🚀 Fetching data from PostgreSQL...")
invoices = pd.read_sql("SELECT * FROM invoices;", engine)
invoices["invoicedate"] = pd.to_datetime(invoices["invoicedate"])
invoices["total"] = invoices["quantity"] * invoices["price"]

# =========================
# 2️⃣ Prepare Monthly Summary
# =========================
invoices["month"] = invoices["invoicedate"].dt.to_period("M")
monthly_data = invoices.groupby("month").agg(
    total_revenue=("total", "sum"),
    total_quantity=("quantity", "sum"),
    unique_customers=("customerid", "nunique"),
    unique_products=("stockcode", "nunique"),
    avg_price=("price", "mean"),
    avg_order_value=("total", "mean")
).reset_index()

# Convert to datetime for feature extraction
monthly_data["month"] = monthly_data["month"].dt.to_timestamp()

# =========================
# 3️⃣ Add Time-Based Features
# =========================
monthly_data["month_number"] = monthly_data["month"].dt.month
monthly_data["quarter"] = monthly_data["month"].dt.quarter

# Lag feature (previous month's revenue)
monthly_data["prev_month_revenue"] = monthly_data["total_revenue"].shift(1)

# Revenue change percentage
monthly_data["revenue_change"] = (
    (monthly_data["total_revenue"] - monthly_data["prev_month_revenue"])
    / monthly_data["prev_month_revenue"]
)
monthly_data = monthly_data.dropna()  # Drop first row (no prev month)

print("✅ Feature-enriched monthly data prepared:")
print(monthly_data.head())

# =========================
# 4️⃣ Model Training
# =========================
features = [
    "total_quantity",
    "unique_customers",
    "unique_products",
    "avg_price",
    "avg_order_value",
    "month_number",
    "quarter",
    "prev_month_revenue",
    "revenue_change",
]
X = monthly_data[features]
y = monthly_data["total_revenue"]

X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, shuffle=False
)

model = GradientBoostingRegressor(n_estimators=300, learning_rate=0.1, max_depth=4)
model.fit(X_train, y_train)

# =========================
# 5️⃣ Predictions & Metrics
# =========================
y_pred = model.predict(X_test)
mae = mean_absolute_error(y_test, y_pred)
r2 = r2_score(y_test, y_pred)

print(f"\n📉 Mean Absolute Error: {mae:,.2f}")
print(f"📊 R² Score: {r2:.4f}")

# =========================
# 6️⃣ Visualization
# =========================
plt.figure(figsize=(10, 5))
plt.plot(y_test.values, label="Actual Revenue", marker="o")
plt.plot(y_pred, label="Predicted Revenue", marker="x")
plt.title("📈 Actual vs Predicted Monthly Revenue (Feature-Enriched Model)")
plt.xlabel("Test Samples (Months)")
plt.ylabel("Revenue (£)")
plt.legend()
plt.tight_layout()
plt.show()
