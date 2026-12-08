import os  # Ortam değişkenlerine erişir.
import logging  # Teknik hataları kaydetmemizi sağlar.
import requests  # HTTP istekleri gönderir.
from dotenv import load_dotenv  # .env dosyasını okumayı sağlar.

load_dotenv()  # Ortam değişkenlerini yükler.

API_KEY = os.getenv("GROQ_API_KEY")  # API anahtarını alır.

logger = logging.getLogger(__name__)  # Bu dosya için logger oluşturur.

SYSTEM_PROMPT = """
Sen deneyimli bir yazılım öğretmenisin.
Soruları basit ve anlaşılır şekilde açıkla.
Bir kısa açıklama ve bir örnek ver.
"""  # Modelin davranışını belirler.


class LLMError(Exception):  # LLM'e özel hata sınıfı oluşturur.
    def __init__(self, status_code: int, message: str):
        self.status_code = status_code  # HTTP hata kodunu saklar.
        super().__init__(message)  # Hata mesajını üst sınıfa gönderir.


def generate_response(message: str) -> str:  # LLM cevabını üretir.

    if not API_KEY:  # API anahtarı eksikse kontrol eder.
        logger.error("Groq API key is missing")
        raise LLMError(503, "Yapay zekâ hizmeti şu anda kullanılamıyor.")

    headers = {
        "Authorization": f"Bearer {API_KEY}",  # Kimlik doğrulaması.
        "Content-Type": "application/json"  # Veri formatı.
    }

    data = {
        "model": "openai/gpt-oss-20b",  # Kullanılacak model.
        "temperature": 0.2,  # Rastlantısallığı azaltır.
        "max_completion_tokens": 1000,  # Çıktı token sınırı.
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

    try:  # Hata oluşabilecek işlemleri çalıştırır.

        response = requests.post(
            "https://api.groq.com/openai/v1/chat/completions",
            headers=headers,  # HTTP başlıklarını gönderir.
            json=data,  # İstek verilerini gönderir.
            timeout=30  # Bağlantı ve okuma zaman aşımı.
        )

        response.raise_for_status()  # Başarısız HTTP durumunda hata fırlatır.

    except requests.exceptions.Timeout:  # Zaman aşımını yakalar.
        logger.error("Groq API request timed out")
        raise LLMError(504, "İstek zaman aşımına uğradı.")

    except requests.exceptions.ConnectionError:  # Bağlantı hatasını yakalar.
        logger.error("Groq API connection failed")
        raise LLMError(503, "Yapay zekâ hizmetine bağlanılamadı.")

    except requests.exceptions.HTTPError:  # HTTP hatalarını yakalar.
        status_code = response.status_code  # Groq'un hata kodunu alır.

        logger.error("Groq API HTTP error: %s", status_code)

        if status_code == 429:  # Kullanım limiti aşılmışsa.
            raise LLMError(429, "Kullanım limitine ulaşıldı.")

        if status_code in (401, 403):  # Yetkilendirme hatası varsa.
            raise LLMError(503, "Yapay zekâ hizmeti şu anda kullanılamıyor.")

        raise LLMError(502, "Yapay zekâ hizmetinden cevap alınamadı.")

    except requests.exceptions.RequestException:  # Diğer istek hatalarını yakalar.
        logger.error("Unexpected Groq API request error")
        raise LLMError(502, "İstek gerçekleştirilirken hata oluştu.")

    try:  # Gelen cevabın yapısını kontrol eder.
        result = response.json()  # JSON cevabını Python verisine dönüştürür.
        answer = result["choices"][0]["message"]["content"]  # Cevabı alır.

    except (ValueError, KeyError, IndexError, TypeError):
        logger.error("Invalid Groq API response")
        raise LLMError(502, "Geçersiz bir yapay zekâ cevabı alındı.")

    if not isinstance(answer, str) or not answer.strip():  # Cevabı doğrular.
        logger.error("Groq API returned an empty response")
        raise LLMError(502, "Yapay zekâ cevap üretemedi.")

    return answer  # Başarılı cevabı döndürür.