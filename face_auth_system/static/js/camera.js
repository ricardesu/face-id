const statusBox = document.getElementById("loginStatus");
const video = document.getElementById("video");
const canvas = document.getElementById("canvas");
const startCamera = document.getElementById("startCamera");
const captureFrame = document.getElementById("captureFrame");

function setStatus(message, type = "info") {
    statusBox.className = `status-message ${type}`;
    statusBox.textContent = message;
}

function getCredentials() {
    return {
        passport_series: document.getElementById("passportSeries")?.value.trim().toUpperCase(),
        login: document.getElementById("login")?.value.trim(),
        password: document.getElementById("password")?.value,
    };
}

function validateCredentials(credentials) {
    if (!credentials.passport_series || !credentials.login || !credentials.password) {
        throw new Error("Введите серию паспорта, логин и пароль.");
    }
}

async function handleResponse(response) {
    const data = await response.json().catch(() => ({}));
    if (!response.ok) {
        throw new Error(data.detail || "Операция не выполнена.");
    }
    setStatus("Face ID подтвержден. Открываю следующий экран...", "success");
    window.location.href = data.redirect;
}

startCamera?.addEventListener("click", async () => {
    try {
        const stream = await navigator.mediaDevices.getUserMedia({ video: true, audio: false });
        video.srcObject = stream;
        setStatus("Камера включена.", "success");
    } catch (error) {
        setStatus(`Нет доступа к камере: ${error.message}`, "error");
    }
});

captureFrame?.addEventListener("click", async () => {
    try {
        const credentials = getCredentials();
        validateCredentials(credentials);
        if (!video.srcObject) {
            throw new Error("Сначала включите камеру.");
        }

        canvas.width = video.videoWidth || 640;
        canvas.height = video.videoHeight || 480;
        canvas.getContext("2d").drawImage(video, 0, 0, canvas.width, canvas.height);
        const image = canvas.toDataURL("image/jpeg", 0.92);
        const mode = captureFrame.dataset.mode === "enroll" ? "enroll" : "login";
        const endpoint = mode === "enroll" ? "/enroll/face" : "/login/face";

        setStatus(mode === "enroll" ? "Создаю Face ID шаблон..." : "Сравниваю Face ID...", "info");
        const response = await fetch(endpoint, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ ...credentials, image }),
        });
        await handleResponse(response);
    } catch (error) {
        setStatus(error.message, "error");
    }
});
