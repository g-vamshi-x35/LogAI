# Vercel entrypoint: Vercel detects the top-level FastAPI `app` in app.py.
from backend.main import app  # noqa: F401
