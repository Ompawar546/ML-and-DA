import os
import pandas as pd
import numpy as np
from sqlalchemy import create_engine
from dotenv import load_dotenv
from sklearn.metrics.pairwise import cosine_similarity

# =============================
# 1️⃣ Load data
# =============================
load_dotenv()
DATABASE_URL = os.getenv("DATABASE_URL")

if not DATABASE_URL:
    raise SystemExit("❌ DATABASE_URL not found in .env")

engine = create_engine(DATABASE_URL)

print("🚀 Fetching data from PostgreSQL...")
invoices = pd.read_sql("SELECT * FROM invoices;", engine)
products = pd.read_sql("SELECT * FROM products;", engine)

# =============================
# 2️⃣ Prepare data
# =============================
print("🧹 Preparing Customer-Product matrix...")
invoices = invoices.dropna(subset=["customerid", "stockcode"])
invoices["quantity"] = invoices["quantity"].clip(lower=0)

customer_product_matrix = (
    invoices.groupby(["customerid", "stockcode"])["quantity"]
    .sum()
    .unstack(fill_value=0)
)

print(f"✅ Matrix shape: {customer_product_matrix.shape}")

# =============================
# 3️⃣ Compute similarity
# =============================
print("🧠 Calculating customer similarity...")
customer_similarity = cosine_similarity(customer_product_matrix)
customer_similarity_df = pd.DataFrame(
    customer_similarity,
    index=customer_product_matrix.index,
    columns=customer_product_matrix.index
)

# =============================
# 4️⃣ Recommend products for a customer
# =============================
def recommend_for_customer(customer_id, n=5):
    if customer_id not in customer_similarity_df.index:
        print("⚠️ Customer not found in dataset.")
        return pd.DataFrame()

    # Find similar customers
    similar_customers = (
        customer_similarity_df[customer_id]
        .sort_values(ascending=False)
        .drop(customer_id)
        .head(5)
        .index
    )

    # Products that this customer already bought
    customer_products = set(
        customer_product_matrix.loc[customer_id][
            customer_product_matrix.loc[customer_id] > 0
        ].index
    )

    # Products bought by similar customers
    similar_customers_products = (
        customer_product_matrix.loc[similar_customers].sum().sort_values(ascending=False)
    )

    # Filter out already purchased products
    recommendations = similar_customers_products[
        ~similar_customers_products.index.isin(customer_products)
    ].head(n)

    recs = products[products["stockcode"].isin(recommendations.index)][
        ["stockcode", "description"]
    ]
    return recs.reset_index(drop=True)

# =============================
# 5️⃣ Flask integration helper
# =============================
def get_recommendations(customer_id, n=5):
    """
    Wrapper for Flask API to return recommendations as list of dicts
    """
    try:
        customer_id = int(customer_id)
        recs = recommend_for_customer(customer_id, n)
        if recs.empty:
            return []
        return recs.to_dict(orient="records")  # [{stockcode:..., description:...}, ...]
    except Exception as e:
        print(f"❌ Error in get_recommendations: {e}")
        return []

