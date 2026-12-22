import os

from app.services.ai.base import AIProvider
from app.services.ai.gemini import GeminiProvider
from app.services.ai.groq import GroqProvider


def get_ai_provider() -> AIProvider:
    provider_name = os.getenv(
        "AI_PROVIDER",
        "groq",
    ).lower()

    if provider_name == "groq":
        return GroqProvider()

    if provider_name == "gemini":
        return GeminiProvider()

    raise RuntimeError(
        f"Unsupported AI provider: {provider_name}"
    )