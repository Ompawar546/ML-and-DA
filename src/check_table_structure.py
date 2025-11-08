import os
import pandas as pd
from sqlalchemy import create_engine, inspect
from dotenv import load_dotenv

# Load environment variables
load_dotenv()
DATABASE_URL = os.getenv("DATABASE_URL")

if not DATABASE_URL:
    raise SystemExit("❌ DATABASE_URL not found in .env file")

# Connect to PostgreSQL
engine = create_engine(DATABASE_URL)
inspector = inspect(engine)

print("🔍 Inspecting database tables...\n")

# List all tables
tables = inspector.get_table_names()
print("📂 Tables found:", tables, "\n")

# Show structure (columns & datatypes)
for table in tables:
    print(f"🧱 Table: {table}")
    columns = inspector.get_columns(table)
    for col in columns:
        print(f"  - {col['name']} ({col['type']})")
    print("\n")

# Show sample data from each table
for table in tables:
    print(f"📊 Sample records from {table}:")
    df = pd.read_sql(f"SELECT * FROM {table} LIMIT 5;", engine)
    print(df)
    print("-" * 60)

print("\n✅ Structure check complete.")
