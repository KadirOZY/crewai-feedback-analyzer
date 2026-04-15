"""
crew.py — Multi-Agent Pipeline

3 uzman agent sıralı çalışır:
1. Veri Çekici  → Müşteri yorumlarını toplar
2. Analist      → Duygu analizi ve özet çıkarır
3. Raporlayıcı  → Sonuçları e-posta ile gönderir

Ollama (yerel) veya OpenAI (bulut) ile çalışabilir.
"""

import os
from crewai import Agent, Task, Crew
from langchain_openai import ChatOpenAI
from src.tools import fetch_customer_reviews, send_email


def get_llm():
    """
    Yapılandırmaya göre LLM seçer.

    LLM_PROVIDER=ollama → Yerel Ollama (Llama3)
    LLM_PROVIDER=openai → OpenAI API (varsayılan)
    """
    provider = os.getenv("LLM_PROVIDER", "openai").lower()

    if provider == "ollama":
        # Ollama yerel sunucu
        return ChatOpenAI(
            model=os.getenv("OLLAMA_MODEL", "llama3"),
            base_url="http://127.0.0.1:11434/v1",
            api_key="not-needed",
            temperature=0.1,
        )
    else:
        # OpenAI API
        return ChatOpenAI(
            model=os.getenv("OPENAI_MODEL", "gpt-4o-mini"),
            temperature=0.1,
        )


def create_crew(recipient_email: str, review_count: int = 30) -> Crew:
    """
    Multi-agent pipeline'ı oluşturur.

    Args:
        recipient_email: Raporun gönderileceği e-posta
        review_count: Çekilecek yorum sayısı
    """
    llm = get_llm()

    # Agent tanımları
    veri_cekici = Agent(
        role="Veri Çekme Uzmanı",
        goal="Müşteri yorumlarını eksiksiz ve hızlı şekilde toplamak.",
        backstory=(
            "Müşteri verileri konusunda uzman bir veri mühendisisin. "
            "Ham veriyi analiz için hazır hale getirirsin."
        ),
        tools=[fetch_customer_reviews],
        llm=llm,
        verbose=True,
        allow_delegation=False,
    )

    analizci = Agent(
        role="Duygu Analiz Uzmanı",
        goal="Müşteri yorumlarından şikayet konularını ve duygu durumunu çıkarmak.",
        backstory=(
            "Duygu analizi ve metin madenciliği konusunda uzman bir veri bilimcisisin. "
            "Yorumlardan örüntüleri tespit eder ve özetlersin."
        ),
        llm=llm,
        verbose=True,
        allow_delegation=False,
    )

    raporlayici = Agent(
        role="Raporlama Uzmanı",
        goal="Analiz sonuçlarını profesyonel bir e-posta raporuna dönüştürüp göndermek.",
        backstory=(
            "Üst yönetime yönelik etkili ve net raporlar hazırlayan "
            "kurumsal iletişim uzmanısın."
        ),
        tools=[send_email],
        llm=llm,
        verbose=True,
        allow_delegation=False,
    )

    # Görev tanımları
    task1 = Task(
        description=f"fetch_customer_reviews aracını kullanarak {review_count} müşteri yorumunu çek.",
        agent=veri_cekici,
        expected_output=f"{review_count} adet müşteri yorumu.",
    )

    task2 = Task(
        description=(
            "Müşteri yorumlarını Türkçe olarak analiz et:\n"
            "1) En çok şikayet edilen 3 konu\n"
            "2) Genel duygu durumu (pozitif/negatif yüzde tahmini)\n"
            "3) Yönetici için 2 cümlelik acil eylem önerisi"
        ),
        agent=analizci,
        context=[task1],
        expected_output="Türkçe, maddeli analiz özeti.",
    )

    task3 = Task(
        description=(
            f"Analiz özetini profesyonel e-posta formatına dönüştür. "
            f"Konu: 'Günlük Müşteri Geri Bildirim Özeti'. "
            f"Alıcı: {recipient_email}. send_email aracıyla gönder."
        ),
        agent=raporlayici,
        context=[task2],
        expected_output="E-posta gönderim onayı.",
    )

    return Crew(
        agents=[veri_cekici, analizci, raporlayici],
        tasks=[task1, task2, task3],
        verbose=True,
    )
