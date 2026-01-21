# backend/youtube.py

import os
import requests
from dotenv import load_dotenv
from pathlib import Path

# --------------------------------------------------
# Load .env explicitly (Windows + uvicorn safe)
# --------------------------------------------------
ENV_PATH = Path(__file__).resolve().parent / ".env"
load_dotenv(dotenv_path=ENV_PATH)

YOUTUBE_API_KEY = os.getenv("YOUTUBE_API_KEY")
YOUTUBE_SEARCH_URL = "https://www.googleapis.com/youtube/v3/search"

print(
    "DEBUG → YouTube API key loaded:",
    YOUTUBE_API_KEY[:6] if YOUTUBE_API_KEY else "None"
)

# --------------------------------------------------
# SAFE EDUCATIONAL QUERY MAP (STRICT)
# --------------------------------------------------

SYMPTOM_TOPICS = {
    # Common pain / symptoms
    "headache": "headache causes prevention home care",
    "fever": "fever causes home care adults",
    "cold": "common cold causes home remedies",
    "cough": "cough causes home care",
    "sore throat": "sore throat causes home remedies",
    "body pain": "body pain causes home care",
    "fatigue": "fatigue causes lifestyle tips",
    "weakness": "weakness causes nutrition tips",
    "dizziness": "dizziness causes prevention tips",
    "nausea": "nausea causes home care",
    "vomiting": "vomiting causes home care",
    "diarrhea": "diarrhea causes home care",
    "constipation": "constipation causes diet tips",
    "stomach pain": "stomach pain causes home care",
    "abdominal pain": "abdominal pain causes home care",
    "chest pain": "chest discomfort causes when to see doctor",

    # Mental health (safe framing)
    "stress": "stress management techniques",
    "anxiety": "anxiety coping techniques",
    "panic": "panic attack coping techniques",
    "depression": "managing depression self care",
    "sleep": "sleep problems causes tips",
    "insomnia": "insomnia causes sleep hygiene",

    # Women-related (educational only)
    "period pain": "period pain management home care",
    "menstrual pain": "menstrual cramps relief tips",
    "irregular periods": "irregular periods causes lifestyle tips",
    "pcos": "pcos lifestyle management awareness",
    "pcod": "pcod lifestyle management awareness",
    "menopause": "menopause symptoms management",
    "pregnancy": "early pregnancy care tips",

    # Skin / ENT
    "itching": "skin itching causes home care",
    "rashes": "skin rashes causes home care",
    "acne": "acne causes skincare tips",
    "hair fall": "hair fall causes prevention tips",
    "ear pain": "ear pain causes home care",
    "eye pain": "eye strain causes prevention tips",
}

DISEASE_AWARENESS_TOPICS = {
    # Chronic disease awareness ONLY
    "diabetes": "diabetes awareness lifestyle management",
    "hypertension": "high blood pressure awareness lifestyle",
    "bp": "blood pressure awareness lifestyle",
    "thyroid": "thyroid disorder awareness lifestyle",
    "asthma": "asthma awareness management tips",
    "arthritis": "arthritis awareness lifestyle tips",
    "anemia": "anemia awareness diet tips",
    "migraine": "migraine awareness triggers management",
    "gastritis": "gastritis awareness diet lifestyle",
    "ulcer": "stomach ulcer awareness lifestyle",

    # Infection awareness (education only)
    "covid": "covid symptoms prevention awareness",
    "flu": "influenza symptoms prevention",
    "dengue": "dengue awareness symptoms prevention",
    "malaria": "malaria awareness prevention",
    "typhoid": "typhoid awareness prevention",
    "uti": "urinary tract infection awareness",
}

# --------------------------------------------------
# Noise words to REMOVE from user input
# --------------------------------------------------

NOISE_WORDS = [
    "location", "severity", "mild", "moderate", "severe",
    "hyderabad", "telangana", "andhra", "tamil nadu",
    "kerala", "karnataka", "maharashtra", "india"
]

# --------------------------------------------------
# Helper Functions
# --------------------------------------------------

def clean_query_for_youtube(query: str) -> str:
    q = query.lower()
    for word in NOISE_WORDS:
        q = q.replace(word, "")
    return q.strip()


def build_safe_query(query: str) -> str:
    """
    Returns a STRICT safe query.
    If no symptom or disease matches → returns empty string.
    """
    q = clean_query_for_youtube(query)

    # 1️⃣ Symptoms (highest priority)
    for key, safe_query in SYMPTOM_TOPICS.items():
        if key in q:
            return safe_query

    # 2️⃣ Disease awareness
    for key, safe_query in DISEASE_AWARENESS_TOPICS.items():
        if key in q:
            return safe_query

    # ❌ NO FALLBACK — prevents unrelated videos
    return ""

# --------------------------------------------------
# Main Function
# --------------------------------------------------

def fetch_youtube_videos(query: str, max_results: int = 5):
    """
    Fetches SAFE, RELEVANT, EDUCATIONAL YouTube videos.
    If no clear symptom/disease is detected → returns NO videos.
    """

    if not YOUTUBE_API_KEY:
        print("DEBUG → YouTube API key not found")
        return []

    safe_query = build_safe_query(query)

    if not safe_query:
        print("DEBUG → No safe symptom detected, skipping YouTube videos")
        return []

    print("DEBUG → YouTube search query:", safe_query)

    params = {
        "part": "snippet",
        "q": safe_query,
        "type": "video",
        "maxResults": max_results,
        "key": YOUTUBE_API_KEY,
        "safeSearch": "strict",
        "relevanceLanguage": "en"
    }

    try:
        response = requests.get(
            YOUTUBE_SEARCH_URL,
            params=params,
            timeout=10
        )

        print("DEBUG → YouTube status code:", response.status_code)

        if response.status_code != 200:
            print("DEBUG → YouTube error response:", response.text)
            return []

        data = response.json()
        videos = []

        for item in data.get("items", []):
            video_id = item.get("id", {}).get("videoId")
            title = item.get("snippet", {}).get("title")

            if video_id and title:
                videos.append({
                    "video_id": video_id,
                    "title": title
                })

        print(f"DEBUG → YouTube videos fetched: {len(videos)}")
        return videos

    except Exception as e:
        print("DEBUG → YouTube exception:", str(e))
        return []
