
import os
from pathlib import Path
from dotenv import load_dotenv
from tavily import TavilyClient

# Load environment variables
BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env")

API_KEY = os.getenv("TAVILY_API_KEY")

if not API_KEY:
    raise ValueError("TAVILY_API_KEY is missing in backend/.env")

# Initialize Tavily client
tavily_client = TavilyClient(api_key=API_KEY)


def search_news_evidence(query):
    """
    Search the web for relevant news and supporting evidence.
    """

    if not isinstance(query, str) or not query.strip():
        return {
            "success": False,
            "error": "Please provide a valid search query.",
            "results": []
        }

    try:
        response = tavily_client.search(
            query=query,
            topic="news",
            search_depth="basic",
            max_results=5
        )

        results = []

        for item in response.get("results", []):
            results.append({
                "title": item.get("title", ""),
                "url": item.get("url", ""),
                "content": item.get("content", ""),
                "score": item.get("score", 0)
            })

        return {
            "success": True,
            "query": query,
            "results": results
        }

    except Exception as error:
        print("Tavily Search Error:", error)

        return {
            "success": False,
            "error": "Unable to retrieve web search results.",
            "results": []
        }
