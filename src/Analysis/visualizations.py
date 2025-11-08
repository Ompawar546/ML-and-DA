import os
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from sqlalchemy import create_engine
from dotenv import load_dotenv
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.cluster import KMeans
import numpy as np

# =====================================================
# 1️⃣ Setup
# =====================================================
load_dotenv()
DATABASE_URL = os.getenv("DATABASE_URL")

if not DATABASE_URL:
    raise SystemExit("❌ DATABASE_URL not found in .env file")

engine = create_engine(DATABASE_URL)
sns.set(style="whitegrid", palette="muted")
plt.rcParams["figure.figsize"] = (10, 6)

print("🚀 Fetching data from PostgreSQL...")

# =====================================================
# 2️⃣ Load Data
# =====================================================
invoices = pd.read_sql("SELECT * FROM invoices;", engine)
products = pd.read_sql("SELECT * FROM products;", engine)

invoices["invoicedate"] = pd.to_datetime(invoices["invoicedate"])
invoices["total"] = invoices["quantity"] * invoices["price"]

# =====================================================
# 3️⃣ Monthly Revenue Trend
# =====================================================
invoices["month"] = invoices["invoicedate"].dt.to_period("M")
monthly_revenue = invoices.groupby("month")["total"].sum().reset_index()
monthly_revenue["month"] = monthly_revenue["month"].astype(str)

plt.figure()
sns.lineplot(data=monthly_revenue, x="month", y="total", marker="o", color="teal")
plt.title("📈 Monthly Revenue Trend")
plt.xlabel("Month")
plt.ylabel("Total Revenue (£)")
plt.xticks(rotation=45)
plt.tight_layout()
plt.show()

# =====================================================
# 4️⃣ Monthly Customer Growth
# =====================================================
monthly_customers = (
    invoices.groupby("month")["customerid"].nunique().reset_index(name="unique_customers")
)
monthly_customers["month"] = monthly_customers["month"].astype(str)

plt.figure()
sns.lineplot(data=monthly_customers, x="month", y="unique_customers", marker="o", color="orange")
plt.title("👥 Monthly Customer Growth")
plt.xlabel("Month")
plt.ylabel("Number of Unique Customers")
plt.xticks(rotation=45)
plt.tight_layout()
plt.show()

# =====================================================
# 5️⃣ Product Clustering & Trend Visualization
# =====================================================
print("🤖 Performing product clustering...")

# Step 1: Merge invoices and products
merged_df = invoices.merge(products, on="stockcode", how="left")

# Step 2: Prepare text data
descriptions = merged_df["description"].dropna().unique()
vectorizer = TfidfVectorizer(stop_words="english", max_features=500)
X = vectorizer.fit_transform(descriptions)

# Step 3: KMeans clustering
n_clusters = 8  # Adjust as needed
kmeans = KMeans(n_clusters=n_clusters, random_state=42, n_init=10)
clusters = kmeans.fit_predict(X)

# Step 4: Create cluster mapping
cluster_map = pd.DataFrame({"description": descriptions, "cluster": clusters})
merged_df = merged_df.merge(cluster_map, on="description", how="left")

# =====================================================
# 🏷️ Identify Top Keywords Per Cluster
# =====================================================
terms = np.array(vectorizer.get_feature_names_out())
print("\n🔍 Top Keywords per Cluster:")
cluster_keywords = {}

for i in range(n_clusters):
    cluster_center = kmeans.cluster_centers_[i]
    top_indices = cluster_center.argsort()[-10:][::-1]
    top_terms = terms[top_indices]
    cluster_keywords[i] = ", ".join(top_terms)
    print(f"Cluster {i}: {', '.join(top_terms)}")

# =====================================================
# ✨ (Optional) Assign Business-Friendly Names
# =====================================================
# 👉 After reading the printed keywords above, manually edit this mapping:
cluster_names = {
    0: "Toys & Games",
    1: "Office Supplies",
    2: "Home Décor",
    3: "Kitchenware",
    4: "Clothing Accessories",
    5: "Seasonal Gifts",
    6: "Party Supplies",
    7: "Stationery",
}

# =====================================================
# 6️⃣ Monthly Cluster Trends
# =====================================================
merged_df["month"] = merged_df["invoicedate"].dt.to_period("M").astype(str)
cluster_trends = (
    merged_df.groupby(["month", "cluster"])["total"]
    .sum()
    .reset_index()
)

# Add readable names
cluster_trends["cluster_name"] = cluster_trends["cluster"].map(cluster_names)

# Step 7: Plot top clusters by revenue
top_clusters = cluster_trends.groupby("cluster_name")["total"].sum().nlargest(5).index
plt.figure(figsize=(12, 6))
sns.lineplot(
    data=cluster_trends[cluster_trends["cluster_name"].isin(top_clusters)],
    x="month",
    y="total",
    hue="cluster_name",
    marker="o",
)
plt.title("🧠 Monthly Revenue Trends by Product Categories (Clusters)")
plt.xlabel("Month")
plt.ylabel("Revenue (£)")
plt.legend(title="Cluster (Category)")
plt.xticks(rotation=45)
plt.tight_layout()
plt.show()

# =====================================================
# 💾 Save cluster results for API use
# =====================================================
os.makedirs("../models", exist_ok=True)

cluster_export = merged_df[["stockcode", "description", "cluster"]].drop_duplicates()
cluster_export.to_csv("../models/product_clusters.csv", index=False)

print("\n💾 Saved product_clusters.csv (with stockcode) for API use.")
print("\n✅ Clustering-based visualizations generated successfully!")
