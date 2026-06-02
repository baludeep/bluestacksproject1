import pandas as pd
import os

# Create processed folder if not exists
os.makedirs("data/processed", exist_ok=True)

print("=" * 60)
print("CREATING MASTER DATASET")
print("=" * 60)

# Load datasets
funds = pd.read_csv("data/raw/01_fund_master.csv")
performance = pd.read_csv("data/raw/07_scheme_performance.csv")

print("\nFund Master Shape:", funds.shape)
print("Performance Shape:", performance.shape)

# Merge datasets
master = performance.merge(
    funds,
    on="amfi_code",
    how="left",
    suffixes=("_perf", "_fund")
)

print("\nMaster Dataset Shape:", master.shape)

# Save
master.to_csv(
    "data/processed/master_dataset.csv",
    index=False
)

print("\nSaved:")
print("data/processed/master_dataset.csv")

print("\nColumns:")
print(master.columns.tolist())

print("\nPreview:")
print(master.head())