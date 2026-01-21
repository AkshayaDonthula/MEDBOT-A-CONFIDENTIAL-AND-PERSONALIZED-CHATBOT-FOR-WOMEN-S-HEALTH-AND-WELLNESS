# backend/main.py

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Dict

from backend.rag import retrieve_context
from backend.llm import generate_answer
from backend.safety import safety_filter, otc_suggestion, FINAL_DISCLAIMER
from backend.youtube import fetch_youtube_videos
from backend.doctors import get_doctor_links


# --------------------------------------------------
# FastAPI App
# --------------------------------------------------

app = FastAPI(
    title="MediBot FemmeCare",
    description="Backend-first AI-powered health awareness chatbot",
    version="1.2.2"
)

# --------------------------------------------------
# CORS Middleware (DEV / SANDBOX SAFE)
# --------------------------------------------------

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],          # Required for Lovable / sandbox tools
    allow_credentials=False,      # Must be False when using "*"
    allow_methods=["*"],
    allow_headers=["*"],
)

# --------------------------------------------------
# Request / Response Schemas
# --------------------------------------------------

class ChatRequest(BaseModel):
    query: str


class DoctorLink(BaseModel):
    platform: str
    title: str
    url: str


class ChatResponse(BaseModel):
    answer: str
    youtube_videos: List[Dict]
    doctor_links: List[DoctorLink]
    disclaimer: str


# --------------------------------------------------
# Health Check Endpoint
# --------------------------------------------------

@app.get("/health")
def health_check():
    return {
        "status": "ok",
        "service": "MediBot FemmeCare backend"
    }


# --------------------------------------------------
# /chat Endpoint
# --------------------------------------------------

@app.post("/chat", response_model=ChatResponse)
def chat_endpoint(request: ChatRequest):
    """
    Single chat endpoint for health awareness queries.

    Provides:
    - Educational health guidance (AI + RAG)
    - Optional OTC medicine mention (examples only)
    - Educational YouTube videos
    - Links to real doctor platforms (India)
    """

    user_query = request.query.strip()

    if not user_query:
        raise HTTPException(
            status_code=400,
            detail="Query cannot be empty."
        )

    try:
        # 1️⃣ Retrieve RAG context (TXT + PDF supported)
        context = retrieve_context(user_query)

        # 2️⃣ Generate LLM response
        raw_answer = generate_answer(context, user_query)

        # 3️⃣ Enforce medical safety rules
        safe_answer = safety_filter(raw_answer)

        # 4️⃣ Optional OTC medicine mention (examples only)
        otc = otc_suggestion(user_query)
        if otc:
            safe_answer = f"{safe_answer}\n\n{otc}"

        # 5️⃣ Fetch YouTube educational videos
        videos = fetch_youtube_videos(user_query, max_results=5)

        # 6️⃣ Fetch doctor platform links (India-specific)
        doctor_links = get_doctor_links(user_query)

        return ChatResponse(
            answer=safe_answer.strip(),
            youtube_videos=videos,
            doctor_links=doctor_links,
            disclaimer=(
                FINAL_DISCLAIMER
                + " Doctor listings are provided for informational purposes only "
                  "and do not constitute medical advice."
            )
        )

    except Exception as e:
        # Prevents backend crash & protects frontend UX
        raise HTTPException(
            status_code=500,
            detail="Unable to process the request at the moment."
        ) from e
