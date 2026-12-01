"""Clean the raw Superstore CSV -> data/superstore_clean.csv (reproducible)."""
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
raw = pd.read_csv(ROOT / "data" / "superstore.csv")
df = raw.dropna(how="all").dropna(subset=["Order ID", "Sales"]).copy()
df["Order Date"] = pd.to_datetime(df["Order Date"], format="mixed")
df["Ship Date"] = pd.to_datetime(df["Ship Date"], format="mixed")
df["Row ID"] = df["Row ID"].astype(int)
df["Quantity"] = df["Quantity"].astype(int)
df["Postal Code"] = df["Postal Code"].astype("Int64")
df = df.drop_duplicates(subset="Row ID")
df["Profit Margin"] = (df["Profit"] / df["Sales"]).round(4)
df["Year"] = df["Order Date"].dt.year
print(f"raw rows: {len(raw):,} -> clean rows: {len(df):,}; nulls: {int(df.isna().sum().sum())}")
df.to_csv(ROOT / "data" / "superstore_clean.csv", index=False)
