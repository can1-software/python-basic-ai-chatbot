from pathlib import Path  # Dosya yollarını yönetir.
from fastapi import FastAPI, HTTPException, Request  # API ve hata yönetimi.
from fastapi.exceptions import RequestValidationError  # Doğrulama hatalarını yakalar.
from fastapi.responses import JSONResponse, FileResponse  # JSON ve dosya cevabı oluşturur.
from fastapi.staticfiles import StaticFiles  # Statik dosyaları sunar.
from pydantic import BaseModel  # Veri yapısını doğrular.
from llm_service import generate_response, LLMError  # LLM servisini yükler.

BASE_DIR = Path(__file__).resolve().parent  # Projenin bulunduğu klasörü alır.

app = FastAPI(title="Basic AI Chatbot")  # FastAPI uygulamasını oluşturur.

app.mount(  # Statik dosyaları tarayıcıya açar.
    "/static",  # Tarayıcıdan erişilecek adres.
    StaticFiles(directory=BASE_DIR / "static"),  # Gerçek klasör konumu.
    name="static"  # Bağlantının adı.
)


class ChatRequest(BaseModel):  # Gelen isteğin veri yapısı.
    message: str  # Kullanıcı mesajı.


@app.exception_handler(RequestValidationError)  # Doğrulama hatalarını yakalar.
async def validation_error(request: Request, exc: RequestValidationError):
    return JSONResponse(
        status_code=422,  # Doğrulama hata kodu.
        content={"detail": "Geçerli bir mesaj gönderiniz."}  # Türkçe hata mesajı.
    )


@app.get("/")  # Ana sayfa endpoint'i.
def home():
    return FileResponse(BASE_DIR / "static/index.html")  # HTML dosyasını döndürür.


@app.get("/health")  # Sağlık kontrolü endpoint'i.
def health():
    return {"status": "ok"}  # API'nin çalıştığını bildirir.


@app.post("/chat")  # Chatbot endpoint'i.
def chat(request: ChatRequest):
    message = request.message.strip()  # Gereksiz boşlukları temizler.

    if not message:  # Boş mesajı kontrol eder.
        raise HTTPException(
            status_code=422,
            detail="Mesaj boş olamaz."
        )

    try:
        answer = generate_response(message)  # LLM'den cevap alır.
        return {"answer": answer}  # Cevabı döndürür.

    except LLMError as error:  # LLM hatalarını yakalar.
        raise HTTPException(
            status_code=error.status_code,
            detail=str(error)
        )