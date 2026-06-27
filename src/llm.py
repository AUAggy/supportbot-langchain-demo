"""LLM factory for OpenAI-compatible providers."""

from __future__ import annotations

from langchain_openai import ChatOpenAI

from src.config import get_llm_settings


def get_llm() -> ChatOpenAI:
    """Create the configured chat model client.

    OpenRouter and Venice.ai expose OpenAI-compatible APIs, so the rest of the
    app can use LangChain's `ChatOpenAI` integration without requiring an
    OpenAI account.
    """
    settings = get_llm_settings()
    return ChatOpenAI(
        model=settings.model,
        api_key=settings.api_key,
        base_url=settings.base_url,
        default_headers=settings.default_headers or None,
        temperature=0,
    )
