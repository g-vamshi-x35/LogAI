// Same-origin API: works locally (uvicorn) and on Vercel.
const API = "/api";

function el(tag, className, text) {
    const node = document.createElement(tag);
    if (className) node.className = className;
    if (text !== undefined) node.textContent = text; // textContent avoids XSS
    return node;
}

function renderResult(container, title, body, isError) {
    const card = el("div", isError ? "file-result error" : "file-result");
    card.appendChild(el("h3", null, title));
    card.appendChild(el("p", null, body));
    container.appendChild(card);
}

async function analyzeLog() {
    const fileInput = document.getElementById("fileInput");
    const button = document.getElementById("analyzeBtn");
    const loading = document.getElementById("loading");
    const results = document.getElementById("results");
    const aiResponse = document.getElementById("aiResponse");

    if (!fileInput.files.length) {
        alert("Please select at least one log file!");
        return;
    }

    button.disabled = true;
    loading.style.display = "block";
    results.style.display = "none";
    aiResponse.replaceChildren();

    for (const file of fileInput.files) {
        const formData = new FormData();
        formData.append("file", file);

        try {
            const response = await fetch(`${API}/analyze`, { method: "POST", body: formData });
            const data = await response.json().catch(() => ({}));
            if (!response.ok) {
                throw new Error(data.detail || `HTTP ${response.status}`);
            }
            renderResult(aiResponse, `📄 ${file.name}`, data.analysis, false);
        } catch (error) {
            renderResult(aiResponse, `❌ ${file.name} — Failed`, `Could not analyze this file: ${error.message}`, true);
        }
    }

    loading.style.display = "none";
    results.style.display = "block";
    button.disabled = false;
    loadHistory();
}

async function loadHistory() {
    const history = document.getElementById("history");
    const list = document.getElementById("historyList");
    try {
        const response = await fetch(`${API}/logs?limit=10`);
        if (!response.ok) return;
        const { logs } = await response.json();
        list.replaceChildren();
        if (!logs.length) return;
        for (const log of logs) {
            const when = new Date(log.created_at).toLocaleString();
            renderResult(list, `📄 ${log.filename} · ${when}`, log.analysis, false);
        }
        history.style.display = "block";
    } catch {
        // History is optional; ignore failures.
    }
}

document.addEventListener("DOMContentLoaded", () => {
    document.getElementById("analyzeBtn").addEventListener("click", analyzeLog);
    loadHistory();
});
