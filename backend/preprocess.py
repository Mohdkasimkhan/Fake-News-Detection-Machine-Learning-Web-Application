
import pandas as pd
import re
import os

print("=" * 55)
print("       TRUTHLENS AI - DATA PREPROCESSING")
print("=" * 55)

# Load Fake and Real news
fake_df = pd.read_csv("../dataset/Fake.csv")
true_df = pd.read_csv("../dataset/True.csv")

# Assign labels
fake_df["label"] = 0
true_df["label"] = 1

# Combine datasets
df = pd.concat([fake_df, true_df], ignore_index=True)

print("\nOriginal Dataset:", df.shape)

# Remove duplicate records
df = df.drop_duplicates()

print("After Removing Duplicates:", df.shape)

# Combine title and article text
df["content"] = df["title"].fillna("") + " " + df["text"].fillna("")

# Text cleaning function
def clean_text(text):
    text = str(text).lower()
    text = re.sub(r"http\S+|www\S+", "", text)
    text = re.sub(r"[^a-zA-Z\s]", " ", text)
    text = re.sub(r"\s+", " ", text).strip()
    return text

# Clean content
df["cleaned_text"] = df["content"].apply(clean_text)

# Remove empty articles
df = df[df["cleaned_text"].str.len() > 0]

# Keep required columns
df = df[["title", "subject", "date", "label", "cleaned_text"]]

# Save cleaned dataset
os.makedirs("../dataset/processed", exist_ok=True)

df.to_csv("../dataset/processed/cleaned_news.csv", index=False)

print("\nFinal Dataset:", df.shape)
print("\nLabel Distribution:")
print(df["label"].value_counts())

print("\nSaved: dataset/processed/cleaned_news.csv")
print("\nPreprocessing Completed Successfully!")
