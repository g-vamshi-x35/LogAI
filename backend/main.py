import logging
import os
from pathlib import Path

from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse

from backend.ai import analyze_log
from backend.database import recent_logs, save_log

logger = logging.getLogger("logai")

PUBLIC_DIR = Path(__file__).resolve().parent.parent / "public"
# Vercel rejects request bodies over 4.5 MB.
MAX_UPLOAD_BYTES = 4 * 1024 * 1024

app = FastAPI(title="LogAI", version="1.1")

app.add_middleware(
    CORSMiddleware,
    allow_origins=os.getenv("CORS_ORIGINS", "*").split(","),
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/api/health")
def health():
    return {"status": "LogAI is running ✅"}


@app.post("/api/analyze")
async def analyze(file: UploadFile = File(...)):
    contents = await file.read()
    if not contents:
        raise HTTPException(status_code=400, detail="The file is empty.")
    if len(contents) > MAX_UPLOAD_BYTES:
        raise HTTPException(status_code=413, detail="File is too large (max 4 MB).")

    log_text = contents.decode("utf-8", errors="replace")

    try:
        analysis = analyze_log(log_text)
    except Exception as exc:
        logger.exception("AI analysis failed")
        raise HTTPException(status_code=502, detail=f"AI analysis failed: {exc}")

    saved = True
    try:
        save_log(file.filename or "unnamed.log", log_text, analysis)
    except Exception:
        # Still return the analysis even if the database write fails.
        logger.exception("Saving to Supabase failed")
        saved = False

    return {"filename": file.filename, "analysis": analysis, "saved": saved}


@app.get("/api/logs")
def list_logs(limit: int = 20):
    try:
        return {"logs": recent_logs(max(1, min(limit, 100)))}
    except Exception as exc:
        logger.exception("Reading from Supabase failed")
        raise HTTPException(status_code=500, detail=f"Database error: {exc}")


# Local development only: on Vercel, files in public/ are served by the CDN.
if not os.getenv("VERCEL"):

    @app.get("/", include_in_schema=False)
    def home():
        return FileResponse(PUBLIC_DIR / "index.html")

    @app.get("/{name}", include_in_schema=False)
    def static_file(name: str):
        path = (PUBLIC_DIR / name).resolve()
        if path.parent != PUBLIC_DIR or not path.is_file():
            raise HTTPException(status_code=404)
        return FileResponse(path)
