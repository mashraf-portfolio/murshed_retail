"""
Thin wrapper over the Anthropic SDK. The API key is read from the environment
(ANTHROPIC_API_KEY) and never leaves the server. The browser talks only to our
/api/chat endpoint.
"""
import os
from anthropic import Anthropic

# Opus 4.8 is the default; override with MURSHED_MODEL if needed.
MODEL = os.environ.get("MURSHED_MODEL", "claude-opus-4-8")
MAX_TOKENS = int(os.environ.get("MURSHED_MAX_TOKENS", "1200"))

_client = None


def client():
    global _client
    if _client is None:
        key = os.environ.get("ANTHROPIC_API_KEY")
        if not key:
            raise RuntimeError(
                "ANTHROPIC_API_KEY is not set. Copy .env.example to .env and add your key."
            )
        _client = Anthropic(api_key=key)
    return _client


def complete(system: str, messages: list) -> str:
    """messages: [{'role':'user'|'assistant','content':str}, ...]"""
    resp = client().messages.create(
        model=MODEL,
        max_tokens=MAX_TOKENS,
        system=system,
        messages=messages,
    )
    return "".join(b.text for b in resp.content if getattr(b, "type", None) == "text").strip()
