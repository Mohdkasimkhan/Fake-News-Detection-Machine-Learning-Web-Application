
import re
import joblib
import os

print("=" * 55)
print("       TRUTHLENS AI - NEWS PREDICTION")
print("=" * 55)

# Load trained model and TF-IDF vectorizer
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

model = joblib.load(
    os.path.join(BASE_DIR, "models", "fake_news_model.pkl")
)

tfidf = joblib.load(
    os.path.join(BASE_DIR, "models", "tfidf_vectorizer.pkl")
)

# Clean input news text
def clean_text(text):
    text = str(text).lower()
    text = re.sub(r"http\S+|www\S+", "", text)
    text = re.sub(r"[^a-zA-Z\s]", " ", text)
    text = re.sub(r"\s+", " ", text).strip()
    return text

# Predict news
def predict_news(news):
    cleaned_news = clean_text(news)
    news_vector = tfidf.transform([cleaned_news])

    prediction = model.predict(news_vector)[0]

    if prediction == 0:
        return "FAKE"
    else:
        return "REAL"


# Take user input
news = input("\nEnter news headline or article: ")

result = predict_news(news)

print("\n" + "=" * 55)
print("PREDICTION RESULT:", result)
print("=" * 55)
