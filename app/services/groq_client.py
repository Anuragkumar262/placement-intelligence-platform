import os
from fastapi import HTTPException, status
from groq import Groq


def get_groq_client() -> Groq:
    """
    Retrieve and construct a Groq client lazily at call time.

    Raises:
        HTTPException(503): If GROQ_API_KEY is not configured or blank.
    """
    api_key = os.getenv("GROQ_API_KEY")
    if not api_key or not api_key.strip():
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="AI features are currently unavailable: GROQ_API_KEY is not configured on the server."
        )
    return Groq(api_key=api_key.strip())


class _ChatCompletionsProxy:
    def create(self, *args, **kwargs):
        real_client = get_groq_client()
        return real_client.chat.completions.create(*args, **kwargs)


class _ChatProxy:
    def __init__(self):
        self.completions = _ChatCompletionsProxy()


class _ModelsProxy:
    def list(self, *args, **kwargs):
        real_client = get_groq_client()
        return real_client.models.list(*args, **kwargs)


class LazyGroqClient:
    """
    A lazy proxy for the Groq client that defers initialization and API key validation
    until an actual API call (such as models.list or chat.completions.create) is made.
    Preserves backward compatibility with unit tests that patch router-level client attributes.
    """
    def __init__(self):
        self.chat = _ChatProxy()
        self.models = _ModelsProxy()

    def __getattr__(self, name: str):
        real_client = get_groq_client()
        return getattr(real_client, name)
