"""Runtime configuration for SupportBot."""

from __future__ import annotations

import os
from dataclasses import dataclass, field

from dotenv import load_dotenv

load_dotenv()

SUPPORTED_PROVIDERS = {"openrouter", "venice"}


def _env(name: str, default: str | None = None) -> str | None:
    value = os.getenv(name, default)
    if value is None:
        return None
    value = value.strip()
    return value or None


def _is_truthy(value: str | None) -> bool:
    return (value or "").strip().lower() in {"1", "true", "yes", "on"}


def _is_placeholder(value: str | None) -> bool:
    if value is None:
        return True
    normalized = value.strip().lower()
    return normalized in {"sk-...", "...", "lsv2_..."} or normalized.endswith("...")


LLM_PROVIDER = (_env("LLM_PROVIDER", "openrouter") or "openrouter").lower()

if LLM_PROVIDER not in SUPPORTED_PROVIDERS:
    raise ValueError(
        f"Unsupported LLM_PROVIDER '{LLM_PROVIDER}'. "
        f"Choose one of: {', '.join(sorted(SUPPORTED_PROVIDERS))}."
    )

if LLM_PROVIDER == "openrouter":
    LLM_MODEL = _env("OPENROUTER_MODEL", "mistralai/mistral-small-3.2-24b-instruct") or "mistralai/mistral-small-3.2-24b-instruct"
    LLM_API_KEY = _env("OPENROUTER_API_KEY")
    LLM_BASE_URL = _env("OPENROUTER_BASE_URL", "https://openrouter.ai/api/v1") or "https://openrouter.ai/api/v1"
else:
    LLM_MODEL = _env("VENICE_MODEL", "llama-3.3-70b") or "llama-3.3-70b"
    LLM_API_KEY = _env("VENICE_API_KEY")
    LLM_BASE_URL = _env("VENICE_BASE_URL", "https://api.venice.ai/api/v1") or "https://api.venice.ai/api/v1"

OPENROUTER_SITE_URL = _env("OPENROUTER_SITE_URL")
OPENROUTER_APP_NAME = _env("OPENROUTER_APP_NAME", "SupportBot LangChain Demo") or "SupportBot LangChain Demo"

EMBEDDING_MODEL = (
    _env("EMBEDDING_MODEL", "sentence-transformers/all-MiniLM-L6-v2")
    or "sentence-transformers/all-MiniLM-L6-v2"
)

LANGCHAIN_PROJECT = _env("LANGCHAIN_PROJECT", "supportbot-mvp") or "supportbot-mvp"
LANGCHAIN_API_KEY = _env("LANGCHAIN_API_KEY")
LANGCHAIN_TRACING_REQUESTED = _is_truthy(_env("LANGCHAIN_TRACING_V2", "true"))
LANGCHAIN_TRACING_ENABLED = LANGCHAIN_TRACING_REQUESTED and not _is_placeholder(LANGCHAIN_API_KEY)

if LANGCHAIN_TRACING_ENABLED:
    os.environ["LANGCHAIN_TRACING_V2"] = "true"
    os.environ["LANGCHAIN_API_KEY"] = LANGCHAIN_API_KEY or ""
    os.environ["LANGCHAIN_PROJECT"] = LANGCHAIN_PROJECT
else:
    os.environ["LANGCHAIN_TRACING_V2"] = "false"


@dataclass(frozen=True)
class LLMSettings:
    """Resolved settings for the selected OpenAI-compatible LLM provider."""

    provider: str
    model: str
    api_key: str
    base_url: str
    default_headers: dict[str, str] = field(default_factory=dict)


def get_llm_settings() -> LLMSettings:
    """Return validated LLM settings for the selected provider."""
    if _is_placeholder(LLM_API_KEY):
        key_name = "OPENROUTER_API_KEY" if LLM_PROVIDER == "openrouter" else "VENICE_API_KEY"
        raise ValueError(
            f"Missing API key for LLM_PROVIDER={LLM_PROVIDER}. "
            f"Set {key_name} in .env."
        )

    headers: dict[str, str] = {}
    if LLM_PROVIDER == "openrouter":
        headers["X-Title"] = OPENROUTER_APP_NAME
        if OPENROUTER_SITE_URL:
            headers["HTTP-Referer"] = OPENROUTER_SITE_URL

    return LLMSettings(
        provider=LLM_PROVIDER,
        model=LLM_MODEL,
        api_key=LLM_API_KEY or "",
        base_url=LLM_BASE_URL,
        default_headers=headers,
    )
