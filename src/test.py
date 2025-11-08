# src/test_db_connection.py

import os
from sqlalchemy import create_engine, text
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# Read DATABASE_URL from .env
DATABASE_URL = os.getenv("DATABASE_URL")

if not DATABASE_URL:
    print("❌ DATABASE_URL not found in .env file.")
    print("Make sure your .env file is in the project root and contains:")
    print("DATABASE_URL=postgresql://<username>:<password>@<hostname>:5432/<dbname>")
    exit()

# Create SQLAlchemy engine
try:
    engine = create_engine(DATABASE_URL)
    with engine.connect() as conn:
        # Run simple test query
        result = conn.execute(text("SELECT version();"))
        version = result.scalar()

        print("✅ Successfully connected to PostgreSQL!")
        print(f"PostgreSQL version: {version}")

except Exception as e:
    print("❌ Database connection failed.")
    print("Error details:", e)
