import os
import pandas as pd
import matplotlib.pyplot as plt
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error, r2_score
from sqlalchemy import create_engine
from dotenv import load_dotenv

# ==========================
# 1️⃣ Setup and Load Data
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

# ==========================
# 2️⃣ Aggregate Monthly Data
# ==========================
invoices["month"] = invoices["invoicedate"].dt.to_period("M")
monthly_data = invoices.groupby("month").agg(
    total_revenue=("total", "sum"),
    total_quantity=("quantity", "sum"),
    unique_customers=("customerid", "nunique"),
    unique_products=("stockcode", "nunique"),
    avg_price=("price", "mean"),
    avg_order_value=("total", "mean"),
).reset_index()

monthly_data["month"] = monthly_data["month"].astype(str)
print("✅ Monthly data prepared:")
print(monthly_data.head())

# ==========================
# 3️⃣ Prepare Features & Target
# ==========================
X = monthly_data[
    ["total_quantity", "unique_customers", "unique_products", "avg_price", "avg_order_value"]
]
y = monthly_data["total_revenue"]

X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42, shuffle=False)

# ==========================
# 4️⃣ Train Random Forest Model
# ==========================
print("\n🌲 Training Random Forest Model...")
model = RandomForestRegressor(
    n_estimators=200,  # number of trees
    max_depth=10,      # limits overfitting
    random_state=42
)
model.fit(X_train, y_train)

# ==========================
# 5️⃣ Predictions & Evaluation
# ==========================
y_pred = model.predict(X_test)

mae = mean_absolute_error(y_test, y_pred)
r2 = r2_score(y_test, y_pred)

print(f"\n📉 Mean Absolute Error: £{mae:,.2f}")
print(f"📊 R² Score: {r2:.4f}")

# ==========================
# 6️⃣ Plot Actual vs Predicted
# ==========================
plt.figure(figsize=(10, 6))
plt.plot(y_test.values, label="Actual Revenue", color="blue", marker="o")
plt.plot(y_pred, label="Predicted Revenue", color="orange", marker="x")
plt.title("💰 Actual vs Predicted Monthly Sales (Random Forest)")
plt.xlabel("Test Month Index")
plt.ylabel("Revenue (£)")
plt.legend()
plt.grid(True)
plt.tight_layout()
plt.show()
