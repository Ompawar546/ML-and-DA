import os
from sqlalchemy import create_engine, text
from dotenv import load_dotenv

# Load environment variables
load_dotenv()
DATABASE_URL = os.getenv("DATABASE_URL")

if not DATABASE_URL:
    raise SystemExit("❌ DATABASE_URL not found in .env file!")

try:
    engine = create_engine(DATABASE_URL)
    print("🚀 Connecting to PostgreSQL...")

    with engine.connect() as conn:
        print("\n🔍 Checking table row counts...\n")
        for table in ["customers", "products", "invoices"]:
            result = conn.execute(text(f"SELECT COUNT(*) FROM {table};"))
            count = result.scalar()
            print(f"📊 {table:<10}: {count:,} rows")

    print("\n✅ Row count check complete.\n")

except Exception as e:
    print(f"❌ Error while checking counts: {e}")
