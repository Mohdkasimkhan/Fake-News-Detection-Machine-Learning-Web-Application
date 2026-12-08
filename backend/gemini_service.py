
import os
import time
from pathlib import Path
from dotenv import load_dotenv
from google import genai
from google.genai import errors

BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env")

API_KEY = os.getenv("GEMINI_API_KEY")

if not API_KEY or API_KEY == "your_gemini_api_key":
    raise ValueError("GEMINI_API_KEY is missing in backend/.env")

client = genai.Client(api_key=API_KEY)

MODEL_NAME = "gemini-3.5-flash-lite"


def generate_news_explanation(news, prediction):
    prompt = f"""
You are an AI news analysis assistant for TruthLens AI.

NEWS:
{news}

MACHINE LEARNING PREDICTION:
{prediction}

Provide these sections:

1. Simple Explanation
2. Key Claims
3. Language Analysis
4. Important Limitations

Rules:
- Do not invent facts or sources.
- Do not claim that news is verified or debunked.
- Treat ML prediction as a model output, not established truth.
- Be neutral and objective.
- Use simple English.
"""

    for attempt in range(3):
        try:
            response = client.models.generate_content(
                model=MODEL_NAME,
                contents=prompt
            )
            return response.text

        except errors.ServerError as error:
            if attempt == 2:
                return "Gemini service is temporarily unavailable. Please try again later."

            print(f"Gemini server busy. Retrying ({attempt + 1}/3)...")
            time.sleep(2 ** (attempt + 1))

        except Exception as error:
            print("Gemini Error:", error)
            return "Unable to generate AI explanation right now."
