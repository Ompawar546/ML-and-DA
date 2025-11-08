import os
import pandas as pd
import matplotlib.pyplot as plt
from sqlalchemy import create_engine
from dotenv import load_dotenv
from xgboost import XGBRegressor
from sklearn.metrics import mean_absolute_error, r2_score
from sklearn.model_selection import train_test_split

# ==========================
# 1️⃣ Load Data
# ==========================
load_dotenv()
DATABASE_URL = os.getenv("DATABASE_URL")

if not DATABASE_URL:
    raise SystemExit("❌ DATABASE_URL not found in .env file")

engine = create_engine(DATABASE_URL)

print("🚀 Fetching data from PostgreSQL...")
invoices = pd.read_sql("SELECT * FROM invoices;", engine)

invoices["invoicedate"] = pd.to_datetime(invoices["invoicedate"])
invoices["total"] = invoices["quantity"] * invoices["price"]
invoices["month"] = invoices["invoicedate"].dt.to_period("M")

# ==========================
# 2️⃣ Aggregate Monthly Data
# ==========================
monthly_data = invoices.groupby("month").agg(
    total_revenue=("total", "sum"),
    total_quantity=("quantity", "sum"),
    unique_customers=("customerid", "nunique"),
    unique_products=("stockcode", "nunique"),
    avg_price=("price", "mean"),
    avg_order_value=("total", "mean")
).reset_index()

# ==========================
# 3️⃣ Feature Engineering
# ==========================
monthly_data["month"] = monthly_data["month"].astype(str)
monthly_data["month_dt"] = pd.to_datetime(monthly_data["month"])
monthly_data["month_num"] = monthly_data["month_dt"].dt.month
monthly_data["year"] = monthly_data["month_dt"].dt.year
monthly_data["quarter"] = monthly_data["month_dt"].dt.quarter
monthly_data["days_in_month"] = monthly_data["month_dt"].dt.days_in_month

print("✅ Monthly data prepared:")
print(monthly_data.head())

# ==========================
# 4️⃣ Train-Test Split
# ==========================
X = monthly_data[[
    "total_quantity", "unique_customers", "unique_products",
    "avg_price", "avg_order_value", "month_num", "quarter", "days_in_month"
]]
y = monthly_data["total_revenue"]

X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.25, shuffle=False)

# ==========================
# 5️⃣ Train XGBoost Model
# ==========================
print("\n🌲 Training XGBoost Model...")
model = XGBRegressor(
    n_estimators=200,
    learning_rate=0.1,
    max_depth=4,
    subsample=0.9,
    colsample_bytree=0.9,
    random_state=42
)
model.fit(X_train, y_train)

y_pred = model.predict(X_test)

# ==========================
# 6️⃣ Evaluation
# ==========================
mae = mean_absolute_error(y_test, y_pred)
r2 = r2_score(y_test, y_pred)

print(f"\n📉 Mean Absolute Error: £{mae:,.2f}")
print(f"📊 R² Score: {r2:.4f}")

# ==========================
# 7️⃣ Plot Actual vs Predicted
# ==========================
plt.figure(figsize=(10, 5))
plt.plot(y_test.values, label="Actual Sales", marker="o", color="blue")
plt.plot(y_pred, label="Predicted Sales", marker="x", color="red")
plt.title("📈 Actual vs Predicted Monthly Sales (XGBoost)")
plt.xlabel("Month Index")
plt.ylabel("Revenue (£)")
plt.legend()
plt.tight_layout()
plt.show()

print("\n✅ XGBoost model training and visualization complete.")
