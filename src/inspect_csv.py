import pandas as pd

file_path = "../data/OnlineRetail.csv"

df = pd.read_csv(file_path, encoding='latin1')  # use latin1 to avoid encoding errors

# Show structure
print("✅ CSV loaded successfully!")
print("\n📊 Dataset shape:", df.shape)
print("\n🧱 Columns:\n", df.columns.tolist())
print("\n🔍 First 5 rows:\n", df.head())

# Check missing values
print("\n❗ Missing values per column:\n", df.isnull().sum())
