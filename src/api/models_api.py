# src/api/models_api.py
import os
import pandas as pd
import numpy as np
from sqlalchemy import create_engine
from dotenv import load_dotenv
from prophet import Prophet
from sklearn.metrics.pairwise import cosine_similarity

load_dotenv()
DATABASE_URL = os.getenv("DATABASE_URL")
if not DATABASE_URL:
    raise SystemExit("DATABASE_URL not found in .env")

engine = create_engine(DATABASE_URL)


# ---------- utility: load invoices table ----------
def load_invoices():
    """Load invoices table into pandas DataFrame."""
    df = pd.read_sql("SELECT * FROM invoices;", engine)
    df["invoicedate"] = pd.to_datetime(df["invoicedate"])
    df["total"] = df["quantity"] * df["price"]
    return df


# ---------- endpoint helper: sample rows ----------
def get_sample_rows(n=5):
    df = load_invoices()
    return df.head(n).to_dict(orient="records")


# ---------- Sales forecast (Prophet) ----------
def forecast_monthly(periods=3):
    """
    Returns a forecast DataFrame (ds, yhat, yhat_lower, yhat_upper).
    periods: how many months to forecast ahead.
    """
    invoices = load_invoices()
    monthly = invoices.groupby(invoices["invoicedate"].dt.to_period("M"))["total"] \
                      .sum().reset_index()
    monthly["month"] = monthly["invoicedate"].dt.to_timestamp()
    df_prophet = monthly.rename(columns={"month": "ds", "total": "y"})[["ds", "y"]]

    # if too few rows, Prophet will still run but warn; we still return forecast
    model = Prophet(yearly_seasonality=True, weekly_seasonality=False, daily_seasonality=False)
    model.fit(df_prophet)

    future = model.make_future_dataframe(periods=periods, freq="M")
    forecast = model.predict(future)
    # choose relevant columns and convert ds to iso string
    out = forecast[["ds", "yhat", "yhat_lower", "yhat_upper"]].copy()
    out["ds"] = out["ds"].dt.strftime("%Y-%m-%d")
    return out.tail(periods + len(df_prophet)).to_dict(orient="records")


# ---------- Recommendations: customer-based collaborative filtering ----------
def recommend_for_customer(customer_id, n=5, top_sim_customers=5):
    """
    Returns top-n recommended products (stockcode, description) for the customer_id.
    This computes customer similarity via purchase counts (cosine similarity).
    """
    invoices = load_invoices()
    products = pd.read_sql("SELECT * FROM products;", engine)

    # prepare matrix
    invoices = invoices.dropna(subset=["customerid", "stockcode"])
    invoices["quantity"] = invoices["quantity"].clip(lower=0)
    cust_prod = invoices.groupby(["customerid", "stockcode"])["quantity"].sum().unstack(fill_value=0)

    if int(customer_id) not in cust_prod.index:
        return []  # no such customer

    # customer similarity
    csim = cosine_similarity(cust_prod)
    csim_df = pd.DataFrame(csim, index=cust_prod.index, columns=cust_prod.index)

    # find top similar customers
    sim_series = csim_df.loc[int(customer_id)].sort_values(ascending=False).drop(labels=int(customer_id))
    top_customers = sim_series.head(top_sim_customers).index.tolist()

    # items customer already has
    customer_items = set(cust_prod.loc[int(customer_id)][cust_prod.loc[int(customer_id)] > 0].index)

    # aggregate items from similar customers and recommend those not seen by target
    candidates = cust_prod.loc[top_customers].sum().sort_values(ascending=False)
    candidates = candidates[~candidates.index.isin(customer_items)].head(n)

    recs = products[products["stockcode"].isin(candidates.index)][["stockcode", "description"]]
    # preserve order of candidates
    recs["order"] = recs["stockcode"].apply(lambda x: list(candidates.index).index(x))
    recs = recs.sort_values("order").drop(columns="order").reset_index(drop=True)

    return recs.to_dict(orient="records")
