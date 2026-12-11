import os
from functools import lru_cache

from dotenv import load_dotenv
from groq import Groq

load_dotenv()

MODEL = os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile")
# Keep the prompt within the model's context window; the tail of a log
# usually holds the most recent (and most relevant) errors.
MAX_LOG_CHARS = 30_000

SYSTEM_PROMPT = """You are LogAI assistant.
Analyze log files and explain:
1. What errors were found
2. How serious they are
3. How to fix them
Keep explanation simple and clear."""


@lru_cache(maxsize=1)
def get_client() -> Groq:
    api_key = os.getenv("GROQ_API_KEY")
    if not api_key:
        raise RuntimeError("GROQ_API_KEY must be set")
    return Groq(api_key=api_key)


def analyze_log(log_text: str) -> str:
    if len(log_text) > MAX_LOG_CHARS:
        log_text = "...[truncated]...\n" + log_text[-MAX_LOG_CHARS:]

    response = get_client().chat.completions.create(
        model=MODEL,
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": f"Analyze this log file:\n{log_text}"},
        ],
    )
    return response.choices[0].message.content or ""


if __name__ == "__main__":
    test_log = """
    ERROR: Database connection failed
    ERROR: NullPointerException at line 42
    WARNING: Memory usage at 90%
    FATAL: Server crashed
    """
    print("AI Analysis:")
    print(analyze_log(test_log))
