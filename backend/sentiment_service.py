from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer

analyzer = SentimentIntensityAnalyzer()


def analyze_sentiment(text):
    if not isinstance(text, str) or not text.strip():
        return {
            "success": False,
            "error": "Please provide valid news text."
        }

    scores = analyzer.polarity_scores(text)

    compound = scores["compound"]

    if compound >= 0.05:
        sentiment = "POSITIVE"
    elif compound <= -0.05:
        sentiment = "NEGATIVE"
    else:
        sentiment = "NEUTRAL"

    return {
        "success": True,
        "sentiment": sentiment,
        "scores": {
            "positive": round(scores["pos"] * 100, 2),
            "negative": round(scores["neg"] * 100, 2),
            "neutral": round(scores["neu"] * 100, 2),
            "compound": round(compound, 4)
        }
    }