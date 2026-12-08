const form = document.getElementById("chat-form"); // Formu alır.
const input = document.getElementById("message-input"); // Mesaj alanını alır.
const messages = document.getElementById("chat-messages"); // Mesaj kapsayıcısını alır.
const button = form.querySelector("button"); // Gönder butonunu alır.

function addMessage(content, role) { // Yeni mesaj oluşturur.

    const div = document.createElement("div"); // Yeni HTML elemanı oluşturur.

    div.className = `message ${role}`; // Mesajın tasarım sınıfını belirler.

    if (role === "assistant" && window.marked && window.DOMPurify) { // AI mesajını biçimlendirir.

        div.classList.add("markdown"); // Markdown tasarımını uygular.

        const html = marked.parse(content); // Markdown metnini HTML'e dönüştürür.

        div.innerHTML = DOMPurify.sanitize(html, {
            FORBID_TAGS: ["img", "iframe"] // İstenmeyen dış içerikleri engeller.
        }); // HTML'i güvenli hale getirerek ekrana ekler.

    } else {

        div.textContent = content; // Diğer mesajları güvenli düz metin olarak ekler.

    }

    messages.appendChild(div); // Mesajı ekrana ekler.

    messages.scrollTop = messages.scrollHeight; // Son mesaja kaydırır.
}

form.addEventListener("submit", async (event) => { // Form gönderimini dinler.

    event.preventDefault(); // Sayfanın yenilenmesini engeller.

    const message = input.value.trim(); // Kullanıcı mesajını alır.

    if (!message || button.disabled) return; // Boş veya eş zamanlı isteği engeller.

    addMessage(message, "user"); // Kullanıcı mesajını gösterir.

    input.value = ""; // Mesaj alanını temizler.
    button.disabled = true; // Butonu pasifleştirir.
    button.textContent = "Bekleyin..."; // Bekleme durumunu gösterir.

    try {

        const response = await fetch(form.action, { // FastAPI'ye istek gönderir.
            method: form.method, // POST metodunu kullanır.
            headers: {
                "Content-Type": "application/json" // JSON veri gönderir.
            },
            body: JSON.stringify({ message }) // Mesajı JSON'a dönüştürür.
        });

        const data = await response.json(); // API cevabını okur.

        if (!response.ok) { // HTTP hatasını kontrol eder.
            throw new Error(data.detail || "Bir hata oluştu."); // Hata oluşturur.
        }

        addMessage(data.answer, "assistant"); // AI cevabını gösterir.

    } catch (error) { // Oluşan hataları yakalar.

        console.error("Chat request failed", error); // Geliştiriciye hata kaydı gösterir.

        addMessage(
            error instanceof TypeError
                ? "Sunucuya bağlanılamadı."
                : "İstek tamamlanamadı.",
            "error"
        ); // Kullanıcıya Türkçe hata mesajı gösterir.

    } finally {

        button.disabled = false; // Butonu aktifleştirir.
        button.textContent = "Gönder"; // Buton metnini geri yükler.
        input.focus(); // Mesaj alanına odaklanır.

    }
});