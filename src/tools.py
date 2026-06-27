"""LangChain tools for SupportBot."""

from __future__ import annotations

import re

import numexpr
from langchain_core.tools import tool

from src.retriever import get_retriever

_ALLOWED_EXPRESSION = re.compile(r"^[0-9\s+\-*/%.(),]+$")
_retriever = None


def _get_retriever_once():
    global _retriever
    if _retriever is None:
        _retriever = get_retriever()
    return _retriever


@tool
def search_docs(query: str) -> str:
    """Search local docs for LangChain, LangGraph, LangSmith, RAG, tools, agents, or LCEL."""
    retriever = _get_retriever_once()
    docs = retriever.invoke(query)

    if not docs:
        return "No relevant documentation found in the local docs corpus."

    results: list[str] = []
    for index, doc in enumerate(docs, start=1):
        source = doc.metadata.get("source", "unknown")
        results.append(f"[Source {index}: {source}]\n{doc.page_content}")

    return "\n\n---\n\n".join(results)


@tool
def calculator(expression: str) -> str:
    """Evaluate an arithmetic expression with numexpr."""
    normalized = expression.replace(",", "")
    if not _ALLOWED_EXPRESSION.fullmatch(normalized):
        return "Error evaluating expression: only arithmetic characters are allowed."

    try:
        result = numexpr.evaluate(normalized).item()
    except ZeroDivisionError:
        return "Error evaluating expression: division by zero."
    except Exception as exc:  # numexpr raises several expression-specific errors.
        return f"Error evaluating expression: {exc}"

    return f"Result: {result}"


TOOLS = [search_docs, calculator]
