"""
Thin wrapper around Groq's free-tier chat completions.
"""
import logging
from groq import Groq

from config.settings import GROQ_API_KEY, GROQ_MODEL

log = logging.getLogger("jarvis.llm")

_client = None


def _get_client():
    global _client
    if _client is None:
        if not GROQ_API_KEY:
            raise RuntimeError(
                "GROQ_API_KEY not set. Add it to .env (get a free key at "
                "console.groq.com)."
            )
        _client = Groq(api_key=GROQ_API_KEY)
    return _client


def ask(system_prompt: str, user_prompt: str, max_tokens: int = 800) -> str:
    client = _get_client()
    resp = client.chat.completions.create(
        model=GROQ_MODEL,
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
        max_tokens=max_tokens,
        temperature=0.4,
    )
    return resp.choices[0].message.content.strip()
