# CrewAI Müşteri Geri Bildirim Analiz Sistemi

CrewAI multi-agent framework'ü ile müşteri yorumlarını otomatik toplayan, analiz eden ve raporlayan bir pipeline. FastAPI üzerinden REST API olarak veya komut satırından çalışır. Ollama (yerel) ve OpenAI (bulut) destekler.

## Mimari

```
                    ┌─────────────────────┐
                    │   FastAPI / CLI      │
                    │   (Tetikleyici)      │
                    └─────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────┐
│                  CrewAI Pipeline                     │
│                                                     │
│  Agent 1: Veri Çekici                               │
│  ├─ Tool: fetch_customer_reviews                    │
│  └─ HuggingFace'den müşteri yorumlarını çeker       │
│                    │                                │
│                    ▼                                │
│  Agent 2: Analist                                   │
│  ├─ Önceki agent'ın çıktısını alır (context)        │
│  └─ Duygu analizi + şikayet tespiti + özet          │
│                    │                                │
│                    ▼                                │
│  Agent 3: Raporlayıcı                               │
│  ├─ Tool: send_email                                │
│  └─ Profesyonel e-posta formatında gönderir         │
│                                                     │
└─────────────────────────────────────────────────────┘
```

## Proje Yapısı

```
├── src/
│   ├── __init__.py
│   ├── tools.py          # Araçlar (veri çekme + e-posta gönderme)
│   └── crew.py           # Agent tanımları, görevler ve pipeline
│
├── api/
│   ├── __init__.py
│   └── app.py            # FastAPI endpoint'leri
│
├── main.py               # CLI giriş noktası (API veya doğrudan çalıştırma)
├── requirements.txt
├── .env.example
├── .gitignore
└── README.md
```

## Teknolojiler

| Teknoloji | Kullanım Amacı |
|-----------|----------------|
| CrewAI | Multi-agent orkestrasyon |
| LangChain + OpenAI | LLM entegrasyonu (GPT-4o-mini) |
| Ollama | Yerel LLM desteği (Llama3) |
| HuggingFace Datasets | Gerçek müşteri yorum verisi |
| FastAPI | REST API sunucusu |
| SMTP | E-posta gönderimi |

## Kurulum

```bash
git clone https://github.com/KadirOZY/crewai-feedback-analyzer.git
cd crewai-feedback-analyzer

python -m venv venv
venv\Scripts\activate        # Windows
# source venv/bin/activate   # Mac/Linux

pip install -r requirements.txt

cp .env.example .env
# .env dosyasını açıp kendi key'lerinizi yazın
```

## Kullanım

### CLI ile doğrudan çalıştırma

```bash
# Varsayılan ayarlarla
python main.py --email alici@mail.com

# Yorum sayısını belirle
python main.py --email alici@mail.com --reviews 50
```

### FastAPI sunucusu olarak

```bash
python main.py --api
```

Swagger UI: `http://127.0.0.1:8000/docs`

```bash
# API üzerinden analiz başlat
curl -X POST http://127.0.0.1:8000/analyze \
  -H "Content-Type: application/json" \
  -d '{"email": "alici@mail.com", "review_count": 30}'
```

### Ollama (Yerel Model) ile

```bash
# .env dosyasında:
LLM_PROVIDER=ollama
OLLAMA_MODEL=llama3

# Ollama çalışıyor olmalı:
ollama serve
ollama pull llama3

# Sonra normal çalıştır:
python main.py --email alici@mail.com
```

## Pipeline Çıktısı

Sistem çalıştığında 3 agent sırayla devreye girer:

1. **Veri Çekici** → HuggingFace'den gerçek HepsiBurada yorumlarını toplar
2. **Analist** → Yorumları analiz eder:
   - En çok şikayet edilen 3 konu
   - Genel duygu durumu (pozitif/negatif yüzde)
   - Yönetici için acil eylem önerisi
3. **Raporlayıcı** → Analizi profesyonel e-posta formatına çevirip gönderir

## Mimari Kararlar

**Ollama + OpenAI dual desteği:** `LLM_PROVIDER` ortam değişkeni ile seçilir. Yerel geliştirmede Ollama (ücretsiz), production'da OpenAI kullanılabilir. Agent kodunda hiçbir şey değişmez.

**CLI + API ikili kullanım:** `main.py --api` ile FastAPI sunucusu başlar, onsuz doğrudan pipeline çalışır. Hızlı test için CLI, entegrasyon için API.

**Modüler tool yapısı:** Araçlar `src/tools.py`'de bağımsız tanımlı. Yeni bir araç eklemek için sadece `@tool` dekoratörlü fonksiyon yazıp agent'a vermek yeterli.

**Görev bağımlılığı:** Task2 Task1'in çıktısını `context=[task1]` ile alır. Agent'lar birbirine doğrudan bağlı değil — görevler üzerinden iletişim kurar.
