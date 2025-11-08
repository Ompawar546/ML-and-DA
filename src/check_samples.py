import os
import pandas as pd
from sqlalchemy import create_engine, text
from dotenv import load_dotenv

# Load environment variables
load_dotenv()
DATABASE_URL = os.getenv("DATABASE_URL")

if not DATABASE_URL:
    raise SystemExit("❌ DATABASE_URL not found in .env")

print("🔍 Checking sample records from each table...")

engine = create_engine(DATABASE_URL)

with engine.connect() as conn:
    for table in ["customers", "products", "invoices"]:
        print(f"\n📊 Sample records from {table}:")
        query = text(f"SELECT * FROM {table} LIMIT 5;")
        df = pd.read_sql(query, conn)
        print(df)

print("\n✅ Sample check complete.")
