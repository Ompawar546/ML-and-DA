import os
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from sqlalchemy import create_engine
from dotenv import load_dotenv
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error, r2_score

# ==========================
# 1️⃣ Setup
# ==========================
load_dotenv()
DATABASE_URL = os.getenv("DATABASE_URL")

engine = create_engine(DATABASE_URL)

print("🚀 Fetching data from PostgreSQL...")
invoices = pd.read_sql("SELECT * FROM invoices;", engine)
invoices["invoicedate"] = pd.to_datetime(invoices["invoicedate"])
invoices["total"] = invoices["quantity"] * invoices["price"]

# ==========================
# 2️⃣ Create monthly dataset
# ==========================
invoices["month"] = invoices["invoicedate"].dt.to_period("M")
monthly_data = invoices.groupby("month").agg(
    total_revenue=("total", "sum"),
    total_quantity=("quantity", "sum"),
    unique_customers=("customerid", "nunique"),
    unique_products=("stockcode", "nunique"),
    avg_price=("price", "mean"),
    avg_order_value=("total", "mean")
).reset_index()

monthly_data["month"] = monthly_data["month"].astype(str)

print("✅ Monthly data prepared:")
print(monthly_data.head())

# ==========================
# 3️⃣ Train-test split
# ==========================
X = monthly_data[["total_quantity", "unique_customers", "unique_products", "avg_price", "avg_order_value"]]
y = monthly_data["total_revenue"]

X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42, shuffle=False)

# ==========================
# 4️⃣ Model training
# ==========================
model = RandomForestRegressor(n_estimators=200, random_state=42)
model.fit(X_train, y_train)

y_pred = model.predict(X_test)

# ==========================
# 5️⃣ Evaluation
# ==========================
mae = mean_absolute_error(y_test, y_pred)
r2 = r2_score(y_test, y_pred)

print(f"\n📉 Mean Absolute Error: {mae:,.2f}")
print(f"📊 R² Score: {r2:.4f}")

# ==========================
# 6️⃣ Plot results
# ==========================
plt.figure(figsize=(10, 6))
plt.plot(y_test.values, label="Actual Revenue", marker="o")
plt.plot(y_pred, label="Predicted Revenue", marker="x")
plt.title("📈 Actual vs Predicted Monthly Revenue (Advanced Model)")
plt.xlabel("Test Samples (Months)")
plt.ylabel("Revenue (£)")
plt.legend()
plt.tight_layout()
plt.show()

print("✅ Advanced Sales Prediction Complete!")
