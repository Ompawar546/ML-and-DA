import sys, os
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

import pandas as pd
from flask import Flask, jsonify, request

from sqlalchemy import create_engine
from recommendation_models.product_recommendation import get_recommendations

from flask_cors import CORS
from dotenv import load_dotenv
from prophet import Prophet
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.cluster import KMeans

# ======================================
# 1️⃣ Setup
# ======================================
load_dotenv()
DATABASE_URL = os.getenv("DATABASE_URL")

app = Flask(__name__)
CORS(app)
engine = create_engine(DATABASE_URL)


# ======================================
# 2️⃣ Helper — Load data
# ======================================
def load_data():
    invoices = pd.read_sql("SELECT * FROM invoices;", engine)
    products = pd.read_sql("SELECT * FROM products;", engine)
    invoices["invoicedate"] = pd.to_datetime(invoices["invoicedate"])
    invoices["total"] = invoices["quantity"] * invoices["price"]
    return invoices, products


# ======================================
# 3️⃣ Auto-run Prophet if missing
# ======================================
def ensure_forecast():
    forecast_file = "../models/prophet_forecast.csv"
    if not os.path.exists(forecast_file):
        invoices, _ = load_data()
        invoices["month"] = invoices["invoicedate"].dt.to_period("M").astype(str)
        monthly_sales = invoices.groupby("month")["total"].sum().reset_index()
        monthly_sales.columns = ["ds", "y"]

        model = Prophet()
        model.fit(monthly_sales)
        future = model.make_future_dataframe(periods=6, freq="M")
        forecast = model.predict(future)

        os.makedirs("../models", exist_ok=True)
        forecast.to_csv(forecast_file, index=False)
        print("✅ Prophet forecast generated automatically!")


# ======================================
# 4️⃣ Auto-run Clustering if missing
# ======================================
def ensure_clusters():
    cluster_file = "../models/product_clusters.csv"
    if not os.path.exists(cluster_file):
        invoices, products = load_data()
        descriptions = products["description"].dropna().unique()
        vectorizer = TfidfVectorizer(stop_words="english", max_features=500)
        X = vectorizer.fit_transform(descriptions)

        n_clusters = 7
        kmeans = KMeans(n_clusters=n_clusters, random_state=42, n_init=10)
        clusters = kmeans.fit_predict(X)

        cluster_df = pd.DataFrame({
            "description": descriptions,
            "cluster": clusters
        })

        os.makedirs("../models", exist_ok=True)
        cluster_df.to_csv(cluster_file, index=False)
        print("✅ Product clusters generated automatically!")


# ======================================
# 5️⃣ Endpoint — Summary (EDA)
# ======================================
@app.route("/api/summary", methods=["GET"])
def summary():
    invoices, products = load_data()
    invoices["month"] = invoices["invoicedate"].dt.to_period("M").astype(str)

    total_revenue = invoices["total"].sum()
    unique_customers = invoices["customerid"].nunique()
    unique_products = products["stockcode"].nunique()
    countries = invoices["country"].nunique()

    monthly_rev = (
        invoices.groupby("month")["total"]
        .sum()
        .reset_index()
        .sort_values("month")
    )

    top_products = (
        invoices.groupby("stockcode")["total"]
        .sum()
        .nlargest(5)
        .reset_index()
        .merge(products, on="stockcode", how="left")[["stockcode", "description", "total"]]
        .fillna("")
        .to_dict(orient="records")
    )

    top_countries = (
        invoices.groupby("country")["total"]
        .sum()
        .nlargest(5)
        .reset_index()
        .to_dict(orient="records")
    )

    return jsonify({
        "summary": {
            "total_revenue": round(total_revenue, 2),
            "unique_customers": int(unique_customers),
            "unique_products": int(unique_products),
            "countries": int(countries)
        },
        "monthly_revenue": {
            "months": monthly_rev["month"].tolist(),
            "revenue": monthly_rev["total"].round(2).tolist()
        },
        "top_products": top_products,
        "top_countries": top_countries
    })


# ======================================
# 6️⃣ Endpoint — Recommendations
# ======================================
@app.route("/api/recommend", methods=["GET"])
def recommend_products():
    customer_id = request.args.get("customer_id")
    if not customer_id:
        return jsonify({"error": "customer_id is required"}), 400

    try:
        recommendations = get_recommendations(customer_id)
        return jsonify({"recommendations": recommendations})
    except Exception as e:
        print("❌ Recommendation API error:", e)
        return jsonify({"error": str(e)}), 500


# ======================================
# 7️⃣ Endpoint — Sales Forecast (Predicted only)
# ======================================
@app.route("/api/sales-forecast", methods=["GET"])
def sales_forecast():
    ensure_forecast()
    df = pd.read_csv("../models/prophet_forecast.csv")

    # Clean numeric columns
    for col in ["yhat", "yhat_lower", "yhat_upper"]:
        df[col] = pd.to_numeric(df[col], errors="coerce")

    df["ds"] = pd.to_datetime(df["ds"]).dt.strftime("%Y-%m")

    # Show only predicted (no actual y)
    return jsonify({
        "months": df["ds"].astype(str).tolist(),
        "predicted": df["yhat"].round(2).fillna(0).tolist(),
        "lower": df["yhat_lower"].round(2).fillna(0).tolist(),
        "upper": df["yhat_upper"].round(2).fillna(0).tolist()
    })


# ======================================
# 8️⃣ Endpoint — Cluster Trends
# ======================================
@app.route("/api/cluster-trends", methods=["GET"])
def cluster_trends():
    try:
        import pandas as pd
        from pathlib import Path

        # Load your cluster trend data
        models_dir = Path(__file__).resolve().parent.parent / "models"
        cluster_file = models_dir / "product_clusters.csv"

        if not cluster_file.exists():
            return jsonify({"error": "Cluster file not found"}), 404

        # Load saved cluster data
        clusters_df = pd.read_csv(cluster_file)

        # Aggregate by cluster (for visualization)
        cluster_summary = (
            clusters_df.groupby("cluster")
            .size()
            .reset_index(name="num_products")
            .sort_values(by="num_products", ascending=False)
        )

        # 👇 Add your cluster keyword meanings here
        cluster_keywords = {
            0: "pink, flower, polkadot, heart, bag, vintage, handbag",
            1: "garden, easter, bunny, metal, hanging, decoration",
            2: "home décor, french, lantern, metal, dish, bathroom",
            3: "party items, candles, wooden, vintage, cutlery, set",
            4: "glassware, bracelet, charm, holder, jar, silver",
            5: "vintage red, retrospot, white, card, bag, box",
            6: "christmas décor, festive, stars, vintage, white, pink",
            7: "ceramic, polkadot, paisley, garden, childs, blue",
        }

        cluster_summary["keywords"] = cluster_summary["cluster"].map(cluster_keywords)

        return jsonify(cluster_summary.to_dict(orient="records"))

    except Exception as e:
        import traceback
        print("❌ Error generating cluster trends:", e)
        print(traceback.format_exc())
        return jsonify({"error": str(e)}), 500



# ======================================
# 9️⃣ ✅ NEW Endpoint — Cluster Summary
# ======================================
@app.route("/api/cluster-summary", methods=["GET"])
def cluster_summary():
    """Returns basic information about generated product clusters"""
    ensure_clusters()
    clusters = pd.read_csv("../models/product_clusters.csv")

    summary = clusters["cluster"].value_counts().reset_index()
    summary.columns = ["cluster", "num_products"]

    return jsonify({
        "total_clusters": int(summary["cluster"].nunique()),
        "cluster_summary": summary.to_dict(orient="records")
    })


# ======================================
# 🔟 Default route
# ======================================
@app.route("/", methods=["GET"])
def home():
    return jsonify({
        "message": "E-Commerce Analytics API",
        "routes": [
            "/api/summary",
            "/api/recommend/<customer_id>",
            "/api/sales-forecast",
            "/api/cluster-trends",
            "/api/cluster-summary"
        ]
    })


# ======================================
# 1️⃣1️⃣ Run Server
# ======================================
if __name__ == "__main__":
    os.makedirs("../models", exist_ok=True)
    ensure_forecast()
    ensure_clusters()
    app.run(debug=True)
