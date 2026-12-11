import os
from functools import lru_cache

from dotenv import load_dotenv
from supabase import Client, create_client

load_dotenv()

LOGS_TABLE = "logs"


@lru_cache(maxsize=1)
def get_client() -> Client:
    """Create the Supabase client lazily so a missing env var doesn't crash startup."""
    url = os.getenv("SUPABASE_URL")
    key = os.getenv("SUPABASE_SERVICE_ROLE_KEY") or os.getenv("SUPABASE_KEY")
    if not url or not key:
        raise RuntimeError("SUPABASE_URL and SUPABASE_SERVICE_ROLE_KEY must be set")
    return create_client(url, key)


def save_log(filename: str, log_text: str, analysis: str) -> dict:
    result = (
        get_client()
        .table(LOGS_TABLE)
        .insert({"filename": filename, "log_text": log_text, "analysis": analysis})
        .execute()
    )
    return result.data[0] if result.data else {}


def recent_logs(limit: int = 20) -> list[dict]:
    result = (
        get_client()
        .table(LOGS_TABLE)
        .select("id, filename, analysis, created_at")
        .order("created_at", desc=True)
        .limit(limit)
        .execute()
    )
    return result.data or []
