"""Optional Streamlit UI for inspecting SupportBot graph runs."""

from __future__ import annotations

from typing import Any

import streamlit as st
from langchain_core.messages import BaseMessage, HumanMessage

from app import extract_sources, latest_trace_info
from eval import tool_names_from_messages
from src.agent import graph

EXAMPLE_QUERIES = [
    "What is LangGraph?",
    "According to the local docs, what codename does the SupportBot LangGraph agent use?",
    "Calculate 1500 * 0.15 / 1000000",
    "How do I create a tool in LangChain?",
    "Summarize LangSmith tracing and evaluation features.",
]


def run_graph(query: str) -> dict[str, Any]:
    """Run the graph and return inspection-friendly fields."""
    final_state = graph.invoke({"messages": [HumanMessage(content=query)]})
    messages: list[BaseMessage] = list(final_state["messages"])
    answer = str(messages[-1].content)
    return {
        "answer": answer,
        "messages": messages,
        "sources": extract_sources(messages),
        "tools": tool_names_from_messages(messages),
        "trace": latest_trace_info(),
    }


def message_label(message: BaseMessage) -> str:
    """Return a compact label for a LangChain message."""
    name = type(message).__name__
    tool_calls = getattr(message, "tool_calls", []) or []
    if tool_calls:
        tools = ", ".join(call.get("name", "unknown") for call in tool_calls)
        return f"{name}: requested {tools}"
    return name


def message_payload(message: BaseMessage) -> dict[str, Any]:
    """Return serializable message details for display."""
    return {
        "type": type(message).__name__,
        "content": getattr(message, "content", ""),
        "tool_calls": getattr(message, "tool_calls", None),
        "response_metadata": getattr(message, "response_metadata", None),
    }


def render_timeline(messages: list[BaseMessage]) -> None:
    """Render the LangGraph message timeline."""
    for index, message in enumerate(messages, start=1):
        st.markdown(f"**{index}. {message_label(message)}**")
        content = getattr(message, "content", "")
        if content:
            st.caption(str(content)[:500])


def main() -> None:
    st.set_page_config(page_title="SupportBot", page_icon="🔎", layout="wide")

    st.title("SupportBot")
    st.caption("Local RAG + tools + LangGraph inspection UI")

    with st.sidebar:
        st.header("Static graph")
        st.code("agent -> tools -> agent -> END", language="text")
        st.markdown("**What to inspect**")
        st.markdown(
            "- Did the model call a tool?\n"
            "- Which tool was used?\n"
            "- Which sources came back?\n"
            "- What did the final answer cite?"
        )

    selected = st.selectbox("Example query", EXAMPLE_QUERIES, index=0)
    query = st.text_area("Question", value=selected, height=90)
    run_clicked = st.button("Run graph", type="primary", disabled=not query.strip())

    if not run_clicked:
        st.info("Enter a question and run the graph. Try the River Otter query to prove local retrieval.")
        return

    with st.spinner("Running LangGraph..."):
        result = run_graph(query.strip())

    st.subheader("Answer")
    st.markdown(result["answer"] or "No answer returned.")

    col1, col2 = st.columns(2)
    with col1:
        st.subheader("Tools used")
        if result["tools"]:
            for tool in result["tools"]:
                st.code(tool, language="text")
        else:
            st.caption("No tools used.")

    with col2:
        st.subheader("Sources")
        if result["sources"]:
            for source in result["sources"]:
                st.code(source, language="text")
        else:
            st.caption("No local sources cited.")

    st.subheader("Execution timeline")
    render_timeline(result["messages"])

    with st.expander("Raw messages"):
        st.json([message_payload(message) for message in result["messages"]])

    with st.expander("LangSmith trace status"):
        st.write(result["trace"])


if __name__ == "__main__":
    main()
