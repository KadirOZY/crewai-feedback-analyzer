"""
main.py — Doğrudan Çalıştırma

API olmadan pipeline'ı komut satırından çalıştırır.

Kullanım:
    python main.py                          # Varsayılan ayarlarla
    python main.py --email alici@mail.com   # Belirli e-postaya
    python main.py --reviews 50             # 50 yorum çek
    python main.py --api                    # FastAPI sunucusunu başlat
"""

import argparse
import os
from dotenv import load_dotenv

load_dotenv()


def run_pipeline(email: str, review_count: int):
    """Multi-agent pipeline'ı çalıştırır."""
    from src.crew import create_crew

    print("=" * 60)
    print("Müşteri Geri Bildirim Analiz Pipeline'ı")
    print("=" * 60)
    print(f"LLM: {os.getenv('LLM_PROVIDER', 'openai')}")
    print(f"Alıcı: {email}")
    print(f"Yorum sayısı: {review_count}")
    print("=" * 60)

    crew = create_crew(recipient_email=email, review_count=review_count)
    result = crew.kickoff()

    print("\n" + "=" * 60)
    print("Sonuç:")
    print("=" * 60)
    print(result)


def run_api():
    """FastAPI sunucusunu başlatır."""
    import uvicorn
    print("API başlatılıyor → http://127.0.0.1:8000/docs")
    uvicorn.run("api.app:app", host="127.0.0.1", port=8000, reload=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Müşteri Geri Bildirim Analiz Sistemi")
    parser.add_argument("--email", type=str, default=os.getenv("RECIPIENT_MAIL"), help="Rapor alıcı e-posta")
    parser.add_argument("--reviews", type=int, default=30, help="Çekilecek yorum sayısı")
    parser.add_argument("--api", action="store_true", help="FastAPI sunucusunu başlat")

    args = parser.parse_args()

    if args.api:
        run_api()
    else:
        if not args.email:
            print("Hata: E-posta adresi belirtilmedi.")
            print("Kullanım: python main.py --email alici@mail.com")
            print("Veya .env dosyasında RECIPIENT_MAIL tanımlayın.")
            exit(1)
        run_pipeline(args.email, args.reviews)
