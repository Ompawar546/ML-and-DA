import os
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from sqlalchemy import create_engine
from dotenv import load_dotenv

# ==========================
# 1️⃣ Setup
# ==========================
load_dotenv()
DATABASE_URL = os.getenv("DATABASE_URL")

if not DATABASE_URL:
    raise SystemExit("❌ DATABASE_URL not found in .env file")

engine = create_engine(DATABASE_URL)

print("🚀 Fetching data from PostgreSQL...")

# ==========================
# 2️⃣ Load Data
# ==========================
customers = pd.read_sql("SELECT * FROM customers;", engine)
products = pd.read_sql("SELECT * FROM products;", engine)
invoices = pd.read_sql("SELECT * FROM invoices;", engine)

print("✅ Data loaded successfully!")
print(f"Customers: {customers.shape}")
print(f"Products: {products.shape}")
print(f"Invoices: {invoices.shape}")

# ==========================
# 3️⃣ Basic Cleanup
# ==========================
invoices["invoicedate"] = pd.to_datetime(invoices["invoicedate"])
invoices["total"] = invoices["quantity"] * invoices["price"]

# ==========================
# 4️⃣ Summary Insights
# ==========================
print("\n📊 Key Insights:")
print(f"Total Revenue: £{invoices['total'].sum():,.2f}")
print(f"Unique Customers: {invoices['customerid'].nunique()}")
print(f"Unique Products: {invoices['stockcode'].nunique()}")
print(f"Countries: {invoices['country'].nunique()}")

# ==========================
# 5️⃣ Visualizations
# ==========================
sns.set(style="whitegrid", palette="muted")
plt.rcParams["figure.figsize"] = (10, 6)

# ---- Top 10 Customers ----
top_customers = (
    invoices.groupby("customerid")["total"].sum()
    .sort_values(ascending=False)
    .head(10)
    .reset_index()
    .merge(customers, on="customerid", how="left")
)

plt.figure()
sns.barplot(data=top_customers, x="customerid", y="total", palette="magma")
plt.title("👥 Top 10 Customers by Spending")
plt.xlabel("Customer ID")
plt.ylabel("Total Spend (£)")
plt.tight_layout()
plt.show()

# ---- Top 10 Selling Products ----
top_products = (
    invoices.groupby("stockcode")["quantity"].sum()
    .sort_values(ascending=False)
    .head(10)
    .reset_index()
    .merge(products, on="stockcode", how="left")
)

plt.figure()
sns.barplot(data=top_products, x="quantity", y="description", palette="viridis")
plt.title("🔥 Top 10 Best-Selling Products")
plt.xlabel("Quantity Sold")
plt.ylabel("Product Description")
plt.tight_layout()
plt.show()

# ---- Revenue by Country ----
country_revenue = (
    invoices.groupby("country")["total"]
    .sum()
    .sort_values(ascending=False)
    .head(10)
    .reset_index()
)

plt.figure()
sns.barplot(data=country_revenue, x="total", y="country", palette="coolwarm")
plt.title("💰 Top 10 Countries by Revenue")
plt.xlabel("Total Revenue (£)")
plt.ylabel("Country")
plt.xticks(
    ticks=plt.xticks()[0],
    labels=[f"£{int(x/1e6)}M" for x in plt.xticks()[0]]
)
plt.tight_layout()
plt.show()


# ---- Monthly Sales Trend ----
invoices["month"] = invoices["invoicedate"].dt.to_period("M")
monthly_sales = invoices.groupby("month")["total"].sum().reset_index()
monthly_sales["month"] = monthly_sales["month"].astype(str)

plt.figure()
sns.lineplot(data=monthly_sales, x="month", y="total", marker="o", color="teal")
plt.title("📈 Monthly Sales Trend")
plt.xlabel("Month")
plt.ylabel("Total Revenue (£)")
plt.xticks(rotation=45)
plt.tight_layout()
plt.show()

print("\n✅ EDA Complete! Visuals displayed successfully.")
