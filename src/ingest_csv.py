# src/ingest_csv.py
import os
import pandas as pd
from sqlalchemy import create_engine
from sqlalchemy.types import Integer, VARCHAR, Text, Numeric, DateTime
from dotenv import load_dotenv

load_dotenv()
DATABASE_URL = os.getenv("DATABASE_URL")
if not DATABASE_URL:
    raise SystemExit("DATABASE_URL not found in .env")

engine = create_engine(DATABASE_URL)

# adjust path relative to this script (script is in src/)
csv_path = os.path.join("..", "data", "OnlineRetail.csv")

print("Reading CSV:", csv_path)
# Use encoding latin1 or ISO-8859-1 (the dataset often needs this)
df = pd.read_csv(csv_path, encoding="latin1", parse_dates=["InvoiceDate"])

print("Rows in raw CSV:", len(df))

# Clean and normalize minimal:
# - strip whitespace from string columns
# - keep CustomerID as numeric (some are NaN)
df['InvoiceNo'] = df['InvoiceNo'].astype(str).str.strip()
df['StockCode'] = df['StockCode'].astype(str).str.strip()
df['Description'] = df['Description'].astype(str).str.strip()
df['Country'] = df['Country'].astype(str).str.strip()

# Create customers table rows
customers = df[['CustomerID', 'Country']].dropna(subset=['CustomerID']).drop_duplicates()
customers = customers.rename(columns={'CustomerID': 'customer_id', 'Country': 'country'})
customers['customer_id'] = customers['customer_id'].astype(int)

print("Unique customers to insert:", len(customers))

# Create products table rows
products = df[['StockCode', 'Description', 'UnitPrice']].drop_duplicates(subset=['StockCode'])
products = products.rename(columns={
    'StockCode': 'stock_code',
    'Description': 'description',
    'UnitPrice': 'unit_price'
})
# Keep unit_price numeric
products['unit_price'] = pd.to_numeric(products['unit_price'], errors='coerce').fillna(0.0)

print("Unique products to insert:", len(products))

# Create invoices table (one row per invoice-line)
invoices = df[['InvoiceNo', 'InvoiceDate', 'CustomerID', 'StockCode', 'Quantity', 'UnitPrice']].copy()
invoices = invoices.rename(columns={
    'InvoiceNo': 'invoice_no',
    'InvoiceDate': 'invoice_date',
    'CustomerID': 'customer_id',
    'StockCode': 'stock_code',
    'Quantity': 'quantity',
    'UnitPrice': 'unit_price'
})

# Convert types
invoices['quantity'] = pd.to_numeric(invoices['quantity'], errors='coerce').fillna(0).astype(int)
invoices['unit_price'] = pd.to_numeric(invoices['unit_price'], errors='coerce').fillna(0.0)
# customer_id can be null (keep as float->nullable)
invoices['customer_id'] = pd.to_numeric(invoices['customer_id'], errors='coerce')

print("Invoice rows prepared:", len(invoices))

# Insert into DB. We use if_exists='append' because tables were created already.
# Write customers first (so foreign keys to customer_id work)
print("Writing customers to DB...")
customers.to_sql(
    "customers",
    engine,
    if_exists="append",
    index=False,
    chunksize=5000,
    dtype={
        "customer_id": Integer(),
        "country": VARCHAR(length=100)
    },
    method="multi"
)
print("Customers written.")

print("Writing products to DB...")
products.to_sql(
    "products",
    engine,
    if_exists="append",
    index=False,
    chunksize=5000,
    dtype={
        "stock_code": VARCHAR(length=50),
        "description": Text(),
        "unit_price": Numeric(10,2)
    },
    method="multi"
)
print("Products written.")

# For invoices, many rows — write in chunks.
print("Writing invoices to DB (this may take a while)...")
invoices.to_sql(
    "invoices",
    engine,
    if_exists="append",
    index=False,
    chunksize=5000,
    dtype={
        "invoice_no": VARCHAR(length=50),
        "invoice_date": DateTime(),
        "customer_id": Integer(),
        "stock_code": VARCHAR(length=50),
        "quantity": Integer(),
        "unit_price": Numeric(10,2)
    },
    method="multi"
)
print("Invoices written.")

print("✅ Data ingestion complete.")
