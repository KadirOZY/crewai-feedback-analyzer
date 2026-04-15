"""
app.py — FastAPI Uygulaması

REST API üzerinden multi-agent pipeline'ı tetikler.
/analyze endpoint'i yorum çekme, analiz ve e-posta gönderimini başlatır.
/health endpoint'i sistem durumunu kontrol eder.
"""

import os
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, EmailStr
from typing import Optional
from dotenv import load_dotenv

load_dotenv()

from src.crew import create_crew

app = FastAPI(
    title="Müşteri Geri Bildirim Analiz API",
    description=(
        "CrewAI multi-agent sistemi ile müşteri yorumlarını çeker, "
        "analiz eder ve sonuçları e-posta ile gönderir."
    ),
    version="1.0.0",
)


class AnalyzeRequest(BaseModel):
    """Analiz isteği modeli."""
    email: Optional[str] = None
    review_count: int = 30

    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "email": "alici@mail.com",
                    "review_count": 30
                }
            ]
        }
    }


class AnalyzeResponse(BaseModel):
    """Analiz cevap modeli."""
    status: str
    message: str
    result: Optional[str] = None


@app.get("/health", tags=["Sistem"])
def health_check():
    """Sistem durumunu kontrol eder."""
    provider = os.getenv("LLM_PROVIDER", "openai")
    return {
        "status": "ok",
        "llm_provider": provider,
        "email_configured": bool(os.getenv("EMAIL_ADDRESS")),
    }


@app.post("/analyze", response_model=AnalyzeResponse, tags=["Analiz"])
def analyze_reviews(request: AnalyzeRequest):
    """
    Multi-agent pipeline'ı başlatır.

    1. Müşteri yorumlarını çeker
    2. Duygu analizi yapar
    3. Sonuçları e-posta ile gönderir
    """
    recipient = request.email or os.getenv("RECIPIENT_MAIL")

    if not recipient:
        raise HTTPException(
            status_code=400,
            detail="E-posta adresi belirtilmedi. Request body'de 'email' gönderin veya .env'de RECIPIENT_MAIL tanımlayın."
        )

    try:
        crew = create_crew(
            recipient_email=recipient,
            review_count=request.review_count,
        )
        result = crew.kickoff()

        return AnalyzeResponse(
            status="success",
            message=f"Analiz tamamlandı. Rapor {recipient} adresine gönderildi.",
            result=str(result),
        )

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Pipeline hatası: {str(e)}")
