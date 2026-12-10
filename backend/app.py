from sentiment_service import analyze_sentiment
from flask import Flask, request, jsonify
from flask_cors import CORS
from flask_jwt_extended import (
    JWTManager,
    jwt_required,
    get_jwt_identity
)
from dotenv import load_dotenv
from pathlib import Path
from datetime import datetime, timezone
from db import db
from auth import auth_bp
from history import history_bp
from gemini_service import generate_news_explanation
from fact_check_service import search_news_evidence
from evidence_service import analyze_evidence
from url_service import extract_article
import joblib
import re
import os

# Load environment variables
BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env")

app = Flask(__name__)
CORS(
    app,
    resources={
        r"/*": {
            "origins": [
                "https://truthlens-ai-git-main-kasim-khan.vercel.app"
            ]
        }
    }
)

# JWT Configuration
jwt_secret = os.getenv("JWT_SECRET_KEY")

if not jwt_secret or jwt_secret == "your_long_random_secret":
    raise ValueError("Please configure JWT_SECRET_KEY in backend/.env")

app.config["JWT_SECRET_KEY"] = jwt_secret
jwt = JWTManager(app)

# Register Blueprints
app.register_blueprint(auth_bp, url_prefix="/api/auth")
app.register_blueprint(history_bp, url_prefix="/api")

# Load ML Model
model = joblib.load(BASE_DIR / "models" / "fake_news_model.pkl")
tfidf = joblib.load(BASE_DIR / "models" / "tfidf_vectorizer.pkl")


# Text Cleaning
def clean_text(text):
    text = str(text).lower()
    text = re.sub(r"http\S+|www\S+", "", text)
    text = re.sub(r"[^a-zA-Z\s]", " ", text)
    text = re.sub(r"\s+", " ", text).strip()
    return text


# Home API
@app.route("/", methods=["GET"])
def home():
    return jsonify({
        "message": "Welcome to TruthLens AI API",
        "status": "Running"
    })


# ML Prediction + Gemini Explanation
@app.route("/predict", methods=["POST"])
@jwt_required()
def predict():

    data = request.get_json(silent=True) or {}
    news = data.get("news", "")

    if not isinstance(news, str) or not news.strip():
        return jsonify({
            "error": "Please provide valid news text."
        }), 400

    cleaned_news = clean_text(news)

    if not cleaned_news:
        return jsonify({
            "error": "News text contains no valid words."
        }), 400

    # Step 1: ML Prediction
    news_vector = tfidf.transform([cleaned_news])
    prediction = model.predict(news_vector)[0]

    result = "FAKE" if prediction == 0 else "REAL"

    # Step 2: Gemini AI Explanation
    ai_explanation = generate_news_explanation(news, result)

    # Step 3: Save Analysis History
    user_id = get_jwt_identity()

    db["analysis_history"].insert_one({
        "user_id": user_id,
        "news": news,
        "prediction": result,
        "ai_explanation": ai_explanation,
        "created_at": datetime.now(timezone.utc)
    })

    # Step 4: Return Response
    return jsonify({
        "prediction": result,
        "ai_explanation": ai_explanation,
        "message": (
            "ML model prediction only. "
            "This is not independent fact verification."
        )
    }), 200


# Tavily Search + Gemini Evidence Analysis
@app.route("/fact-check", methods=["POST"])
@jwt_required()
def fact_check():

    data = request.get_json(silent=True) or {}
    query = data.get("query", "")

    if not isinstance(query, str) or not query.strip():
        return jsonify({
            "error": "Please provide a valid search query."
        }), 400

    # Step 1: Search web using Tavily
    evidence = search_news_evidence(query)

    if not evidence.get("success"):
        return jsonify({
            "error": evidence.get("error", "Web search failed."),
            "search_results": []
        }), 503

    search_results = evidence.get("results", [])

    # Step 2: Analyze retrieved evidence using Gemini
    analysis = analyze_evidence(query, search_results)

    if not analysis.get("success"):
        return jsonify({
            "error": analysis.get("error", "Evidence analysis failed."),
            "search_results": search_results
        }), 502

    # Step 3: Return evidence assessment
    return jsonify({
        "query": query,
        "search_results": search_results,
        "evidence_analysis": analysis,
        "message": (
            "AI-generated evidence assessment. "
            "Review original sources before drawing conclusions."
        )
    }), 200


# Extract News Article from URL
@app.route("/extract-url", methods=["POST"])
@jwt_required()
def extract_url():

    data = request.get_json(silent=True) or {}
    url = data.get("url", "")

    if not isinstance(url, str) or not url.strip():
        return jsonify({
            "error": "Please provide a valid article URL."
        }), 400

    if len(url) > 2048:
        return jsonify({
            "error": "URL is too long."
        }), 400

    # Extract article content
    article = extract_article(url.strip())

    if not article.get("success"):
        return jsonify({
            "error": article.get(
                "error",
                "Unable to extract article."
            )
        }), 400

    # Return extracted article
    return jsonify({
        "success": True,
        "title": article["title"],
        "url": article["url"],
        "text": article["text"],
        "word_count": article["word_count"],
        "message": "Article extracted successfully."
    }), 200
   # Sentiment Analysis API
@app.route("/sentiment", methods=["POST"])
@jwt_required()
def sentiment_analysis():
    data = request.get_json(silent=True) or {}
    news = data.get("news", "")

    result = analyze_sentiment(news)

    if not result["success"]:
        return jsonify(result), 400

    return jsonify(result), 200
# Run Flask Application
if __name__ == "__main__":
    app.run(debug=True, port=5000)
