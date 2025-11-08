import os
from sqlalchemy import create_engine, text
from dotenv import load_dotenv

# Load .env file
load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL")

if not DATABASE_URL:
    raise SystemExit("❌ DATABASE_URL not found in .env file")

engine = create_engine(DATABASE_URL)

print("🔧 Connecting to database and creating tables...")
with engine.begin() as conn:
    sql = open("../sql/create_tables.sql", "r", encoding="utf-8").read().strip()
    if not sql:
        raise SystemExit("❌ SQL file is empty or not found.")
    conn.execute(text(sql))

print("✅ Tables created successfully (customers, products, invoices).")
