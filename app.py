"""CLI entrypoint for SupportBot."""

from __future__ import annotations

import re
import sys
from collections.abc import Sequence

from langchain_core.messages import BaseMessage, HumanMessage
from langsmith import Client

from src.agent import graph
from src.config import LANGCHAIN_PROJECT, LANGCHAIN_TRACING_ENABLED

_SOURCE_RE = re.compile(r"data/docs/[A-Za-z0-9_.-]+\.md")


def extract_sources(messages: Sequence[BaseMessage]) -> list[str]:
    """Extract local source filenames from graph messages."""
    sources: set[str] = set()
    for message in messages:
        content = getattr(message, "content", "")
        if isinstance(content, str):
            sources.update(_SOURCE_RE.findall(content))
    return sorted(sources)


def latest_trace_info() -> str:
    """Return best-effort LangSmith trace information."""
    if not LANGCHAIN_TRACING_ENABLED:
        return "LangSmith tracing disabled or no LangSmith API key configured."

    try:
        client = Client()
        runs = list(client.list_runs(project_name=LANGCHAIN_PROJECT, execution_order=1, limit=1))
    except Exception as exc:
        return f"LangSmith trace unavailable for project '{LANGCHAIN_PROJECT}': {exc}"

    if not runs:
        return f"LangSmith project '{LANGCHAIN_PROJECT}' has no root runs yet."

    run = runs[0]
    run_url = getattr(run, "url", None)
    if run_url:
        return f"LangSmith trace: {run_url}"
    return f"LangSmith project: {LANGCHAIN_PROJECT}; latest root run id: {run.id}"


def run_query(query: str) -> str:
    """Run one query through the SupportBot graph."""
    initial_state = {"messages": [HumanMessage(content=query)]}
    final_state = graph.invoke(initial_state)
    messages = final_state["messages"]
    answer = messages[-1].content

    print(f"Query: {query}\n")
    print(f"Answer:\n{answer}\n")

    sources = extract_sources(messages)
    if sources:
        print("Sources:")
        for source in sources:
            print(f"- {source}")
        print()

    print(latest_trace_info())
    return str(answer)


def main(argv: list[str]) -> int:
    if len(argv) < 2:
        print('Usage: python app.py "Your question here"')
        return 1

    query = " ".join(argv[1:]).strip()
    if not query:
        print('Usage: python app.py "Your question here"')
        return 1

    run_query(query)
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
