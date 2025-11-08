import os
import pandas as pd
import matplotlib.pyplot as plt
from sklearn.model_selection import train_test_split
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sqlalchemy import create_engine
from dotenv import load_dotenv

# =========================
# 1️⃣ Connect to Database
# =========================
load_dotenv()
DATABASE_URL = os.getenv("DATABASE_URL")
if not DATABASE_URL:
    raise SystemExit("❌ DATABASE_URL not found!")

engine = create_engine(DATABASE_URL)
print("🚀 Fetching data from PostgreSQL...")

# Load invoices table
invoices = pd.read_sql("SELECT * FROM invoices;", engine)
invoices["invoicedate"] = pd.to_datetime(invoices["invoicedate"])
invoices["total"] = invoices["quantity"] * invoices["price"]

# =========================
# 2️⃣ Prepare Monthly Sales Data
# =========================
# Group by month and sum total sales
invoices["month"] = invoices["invoicedate"].dt.to_period("M")
monthly_sales = invoices.groupby("month")["total"].sum().reset_index()
monthly_sales["month"] = monthly_sales["month"].astype(str)

# Create numeric month index (for regression)
monthly_sales["month_num"] = range(1, len(monthly_sales) + 1)

print("\n📊 Monthly sales data ready:")
print(monthly_sales.head())

# =========================
# 3️⃣ Train-Test Split
# =========================
X = monthly_sales[["month_num"]]   # independent variable
y = monthly_sales["total"]         # target variable (sales)

X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, shuffle=False)

# =========================
# 4️⃣ Train Model
# =========================
model = LinearRegression()
model.fit(X_train, y_train)

# =========================
# 5️⃣ Evaluate
# =========================
y_pred = model.predict(X_test)

mae = mean_absolute_error(y_test, y_pred)
mse = mean_squared_error(y_test, y_pred)
r2 = r2_score(y_test, y_pred)

print("\n📈 Model Evaluation:")
print(f"MAE: {mae:.2f}")
print(f"MSE: {mse:.2f}")
print(f"R²: {r2:.4f}")

# =========================
# 6️⃣ Visualize Actual vs Predicted
# =========================
plt.figure(figsize=(10,5))
plt.plot(X_test, y_test, label="Actual Sales", marker='o')
plt.plot(X_test, y_pred, label="Predicted Sales", marker='x')
plt.title("🧾 Actual vs Predicted Monthly Sales")
plt.xlabel("Month Number")
plt.ylabel("Sales (£)")
plt.legend()
plt.tight_layout()
plt.show()

# =========================
# 7️⃣ Forecast Future Sales
# =========================
future_months = pd.DataFrame({"month_num": range(len(monthly_sales)+1, len(monthly_sales)+7)})
future_preds = model.predict(future_months)

print("\n🔮 Predicted Sales for Next 6 Months:")
for i, pred in enumerate(future_preds, 1):
    print(f"Month +{i}: £{pred:,.2f}")
