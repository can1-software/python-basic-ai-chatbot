import os  # Ortam değişkenlerine erişir.
import requests  # HTTP istekleri gönderir.
from dotenv import load_dotenv  # .env dosyasını okumayı sağlar.

load_dotenv()  # Ortam değişkenlerini yükler.

API_KEY = os.getenv("GROQ_API_KEY")  # API anahtarını alır.

SYSTEM_PROMPT = """
Sen deneyimli bir yazılım öğretmenisin.
Soruları basit ve anlaşılır şekilde açıkla.
Bir kısa açıklama ve bir örnek ver.
"""  # Modelin davranışını belirler.

message = input("Sorunuz: ")  # Kullanıcıdan mesaj alır.

headers = {
    "Authorization": f"Bearer {API_KEY}",  # Kimlik doğrulaması yapar.
    "Content-Type": "application/json"  # Veri formatını belirtir.
}

data = {
    "model": "openai/gpt-oss-20b",  # Kullanılacak model.
    "temperature": 0.2,  # Rastlantısallığı azaltır.
    "max_completion_tokens": 500,  # Üretilebilecek toplam çıktı token sınırı.
    "messages": [
        {
            "role": "system",  # Sistem mesajının rolü.
            "content": SYSTEM_PROMPT  # Modelin talimatları.
        },
        {
            "role": "user",  # Kullanıcı mesajının rolü.
            "content": message  # Kullanıcının sorusu.
        }
    ]
}

response = requests.post(  # Groq API'ye istek gönderir.
    "https://api.groq.com/openai/v1/chat/completions",
    headers=headers,  # HTTP başlıklarını gönderir.
    json=data,  # İstek verilerini gönderir.
    timeout=30  # Bağlantı ve okuma zaman aşımı.
)

response.raise_for_status()  # Başarısız HTTP durumunda hata oluşturur.

result = response.json()  # JSON cevabını Python verisine dönüştürür.

answer = result["choices"][0]["message"]["content"]  # Modelin cevabını alır.

usage = result["usage"]  # Token kullanım bilgilerini alır.

print(answer)  # Modelin cevabını gösterir.
print("Girdi token:", usage["prompt_tokens"])  # Girdi token sayısı.
print("Çıktı token:", usage["completion_tokens"])  # Çıktı token sayısı.
print("Toplam token:", usage["total_tokens"])  # Toplam token tüketimi.
print("Bitiş nedeni:", result["choices"][0]["finish_reason"])  # Cevabın neden bittiği.