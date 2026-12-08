
import pandas as pd
import os
import joblib

from sklearn.model_selection import train_test_split
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.linear_model import PassiveAggressiveClassifier
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix

print("=" * 60)
print("       TRUTHLENS AI - MODEL TRAINING")
print("=" * 60)

# Load processed dataset
df = pd.read_csv("../dataset/processed/cleaned_news.csv")

X = df["cleaned_text"]
y = df["label"]

# Split dataset
X_train, X_test, y_train, y_test = train_test_split(
    X, y,
    test_size=0.20,
    random_state=42,
    stratify=y
)

print("\nTraining Records:", len(X_train))
print("Testing Records:", len(X_test))

# TF-IDF feature extraction
tfidf = TfidfVectorizer(
    max_features=50000,
    stop_words="english",
    ngram_range=(1, 2),
    max_df=0.95,
    min_df=2
)

X_train_tfidf = tfidf.fit_transform(X_train)
X_test_tfidf = tfidf.transform(X_test)

print("\nTF-IDF Features:", X_train_tfidf.shape[1])

# Models
models = {
    "Logistic Regression": LogisticRegression(max_iter=1000),
    "Passive Aggressive": PassiveAggressiveClassifier(max_iter=1000, random_state=42)
}

results = {}

for name, model in models.items():

    print("\n" + "=" * 45)
    print("Training:", name)

    model.fit(X_train_tfidf, y_train)

    predictions = model.predict(X_test_tfidf)

    accuracy = accuracy_score(y_test, predictions)

    results[name] = accuracy

    print("Accuracy:", round(accuracy * 100, 2), "%")

    print("\nClassification Report:")
    print(classification_report(y_test, predictions))

    print("\nConfusion Matrix:")
    print(confusion_matrix(y_test, predictions))

# Select best model by accuracy
best_model_name = max(results, key=results.get)
best_model = models[best_model_name]

# Save model and vectorizer
os.makedirs("../backend/models", exist_ok=True)

joblib.dump(best_model, "../backend/models/fake_news_model.pkl")
joblib.dump(tfidf, "../backend/models/tfidf_vectorizer.pkl")

print("\n" + "=" * 60)
print("MODEL COMPARISON")
print("=" * 60)

for name, accuracy in results.items():
    print(name, ":", round(accuracy * 100, 2), "%")

print("\nBest Model:", best_model_name)
print("Model training completed!")
