import os
import pandas as pd
from sqlalchemy import create_engine
from dotenv import load_dotenv
import psycopg2

# Load environment variables
load_dotenv()
DATABASE_URL = os.getenv("DATABASE_URL")

if not DATABASE_URL:
    raise SystemExit("❌ DATABASE_URL not found in .env")

print("📦 Loading dataset...")
df = pd.read_csv("../data/OnlineRetail.csv", encoding="ISO-8859-1")
print(f"✅ CSV loaded! {df.shape[0]} rows, {df.shape[1]} columns")

print("🧹 Cleaning data...")
df = df.dropna(subset=["CustomerID"])
df["CustomerID"] = df["CustomerID"].astype(int)
df["InvoiceDate"] = pd.to_datetime(df["InvoiceDate"], errors="coerce")
df = df.drop_duplicates()
df = df[(df["Quantity"] > 0) & (df["UnitPrice"] > 0)]

# Split into separate tables
customers = df[["CustomerID", "Country"]].drop_duplicates().rename(
    columns={"CustomerID": "customerid", "Country": "country"}
)
products = df[["StockCode", "Description"]].drop_duplicates().rename(
    columns={"StockCode": "stockcode", "Description": "description"}
)
invoices = df.rename(
    columns={
        "InvoiceNo": "invoiceno",
        "StockCode": "stockcode",
        "Quantity": "quantity",
        "InvoiceDate": "invoicedate",
        "UnitPrice": "price",
        "CustomerID": "customerid",
        "Country": "country",
    }
)[["invoiceno", "stockcode", "quantity", "invoicedate", "price", "customerid", "country"]]

print("🚀 Connecting to PostgreSQL (local)...")
engine = create_engine(DATABASE_URL)
conn = engine.raw_connection()
cur = conn.cursor()

# Use smaller chunks for stability
batch_size = 2000  

try:
    print("🧨 Clearing old data...")
    cur.execute("TRUNCATE TABLE invoices, products, customers RESTART IDENTITY CASCADE;")
    conn.commit()

    print("📥 Inserting customers (in chunks)...")
    for i in range(0, len(customers), batch_size):
        batch = customers.iloc[i:i+batch_size]
        args = [tuple(x) for x in batch.to_numpy()]
        cur.executemany(
            """
            INSERT INTO customers (customerid, country)
            VALUES (%s, %s)
            ON CONFLICT (customerid) DO NOTHING;
            """,
            args,
        )
        conn.commit()

    print("📦 Inserting products (in chunks)...")
    for i in range(0, len(products), batch_size):
        batch = products.iloc[i:i+batch_size]
        args = [tuple(x) for x in batch.to_numpy()]
        cur.executemany(
            """
            INSERT INTO products (stockcode, description)
            VALUES (%s, %s)
            ON CONFLICT (stockcode) DO NOTHING;
            """,
            args,
        )
        conn.commit()

    print("🧾 Inserting invoices (in chunks)...")
    for i in range(0, len(invoices), batch_size):
        batch = invoices.iloc[i:i+batch_size]
        args = [tuple(x) for x in batch.to_numpy()]
        cur.executemany(
            """
            INSERT INTO invoices (invoiceno, stockcode, quantity, invoicedate, price, customerid, country)
            VALUES (%s, %s, %s, %s, %s, %s, %s);
            """,
            args,
        )
        conn.commit()

    print("✅ Data successfully loaded into PostgreSQL!")

except Exception as e:
    print("❌ Error while inserting:", e)
    conn.rollback()

finally:
    cur.close()
    conn.close()
