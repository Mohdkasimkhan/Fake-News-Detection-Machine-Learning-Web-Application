
import os
from pathlib import Path
from pymongo import MongoClient
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent

load_dotenv(BASE_DIR / ".env")

MONGO_URI = os.getenv("MONGO_URI")

if not MONGO_URI or "YOUR_PASSWORD" in MONGO_URI:
    raise ValueError("Configure MONGO_URI in backend/.env")

client = MongoClient(
    MONGO_URI,
    serverSelectionTimeoutMS=5000
)

db = client["truthlens_db"]

# Run connection test when this file is executed directly
if __name__ == "__main__":
    try:
        client.admin.command("ping")
        print("MongoDB Status: Connected Successfully!")
        print("Database Name:", db.name)
    except Exception as error:
        print("MongoDB Connection Failed:", error)
