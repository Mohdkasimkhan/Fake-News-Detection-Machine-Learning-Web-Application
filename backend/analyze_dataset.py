
import pandas as pd
import os

# Dataset paths
FAKE_PATH = "../dataset/Fake.csv"
TRUE_PATH = "../dataset/True.csv"

print("=" * 60)
print("       TRUTHLENS AI - DATASET ANALYSIS")
print("=" * 60)

# Load datasets
fake_df = pd.read_csv(FAKE_PATH)
true_df = pd.read_csv(TRUE_PATH)

# Add labels
fake_df["label"] = "FAKE"
true_df["label"] = "REAL"

# Combine datasets
df = pd.concat([fake_df, true_df], ignore_index=True)

print("\n1. DATASET INFORMATION")
print("-" * 40)
print("Total Fake News:", len(fake_df))
print("Total Real News:", len(true_df))
print("Total Records:", len(df))

print("\n2. DATASET COLUMNS")
print("-" * 40)
print(df.columns.tolist())

print("\n3. MISSING VALUES")
print("-" * 40)
print(df.isnull().sum())

print("\n4. DUPLICATE RECORDS")
print("-" * 40)
print("Duplicates:", df.duplicated().sum())

print("\n5. SAMPLE FAKE NEWS")
print("-" * 40)
print(fake_df.head(2).to_string(index=False))

print("\n6. SAMPLE REAL NEWS")
print("-" * 40)
print(true_df.head(2).to_string(index=False))

print("\n7. CLASS DISTRIBUTION")
print("-" * 40)
print(df["label"].value_counts())

print("\nAnalysis completed successfully!")
