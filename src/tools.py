"""
tools.py — Agent Araçları

Veri çekme ve e-posta gönderme araçları.
Her araç bağımsız çalışır ve hata durumunda açıklayıcı mesaj döner.
"""

import os
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from crewai_tools import tool
from datasets import load_dataset


@tool
def fetch_customer_reviews(limit: int = 30) -> str:
    """
    HuggingFace'deki hepsiburada_yorumlar veri setinden
    gerçek müşteri yorumlarını çeker.

    Args:
        limit: Çekilecek yorum sayısı (varsayılan: 30)

    Returns:
        Müşteri yorumlarını içeren metin
    """
    try:
        ds = load_dataset("alibayram/hepsiburada_yorumlar", split="train")

        yorumlar = []
        for i in range(min(limit, len(ds))):
            yorum = ds[i]["yorum"].replace("\n", " ").strip()
            yorumlar.append(f"Yorum {i+1}: {yorum}")

        return "\n".join(yorumlar)

    except Exception as e:
        return f"Veri çekme hatası: {e}"


@tool
def send_email(recipient_email: str, subject: str, body: str) -> str:
    """
    Analiz raporunu SMTP üzerinden e-posta olarak gönderir.

    Args:
        recipient_email: Alıcı e-posta adresi
        subject: E-posta konusu
        body: E-posta içeriği

    Returns:
        Başarı veya hata mesajı
    """
    smtp_server = os.getenv("SMTP_SERVER")
    smtp_port = int(os.getenv("SMTP_PORT", 587))
    email_address = os.getenv("EMAIL_ADDRESS")
    email_password = os.getenv("EMAIL_PASSWORD")

    if not all([smtp_server, email_address, email_password]):
        return "Hata: E-posta ayarları eksik. .env dosyasını kontrol edin."

    if not body or len(body) < 5:
        return "Hata: E-posta içeriği boş veya çok kısa."

    try:
        msg = MIMEMultipart()
        msg["From"] = email_address
        msg["To"] = recipient_email
        msg["Subject"] = subject
        msg.attach(MIMEText(body, "plain", "utf-8"))

        with smtplib.SMTP(smtp_server, smtp_port) as server:
            server.starttls()
            server.login(email_address, email_password)
            server.sendmail(email_address, recipient_email, msg.as_string())

        return f"E-posta {recipient_email} adresine gönderildi."

    except smtplib.SMTPAuthenticationError:
        return "Hata: E-posta kimlik doğrulaması başarısız. Uygulama şifresini kontrol edin."
    except Exception as e:
        return f"E-posta hatası: {e}"
