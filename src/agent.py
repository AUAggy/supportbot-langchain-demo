"""LangGraph agent for SupportBot."""

from __future__ import annotations

from typing import Annotated, Sequence, TypedDict

from langchain_core.messages import BaseMessage, SystemMessage, ToolMessage
from langgraph.graph import END, StateGraph, add_messages

from src.llm import get_llm
from src.tools import TOOLS

SYSTEM_PROMPT = """You are SupportBot, a local demo agent for the LangChain ecosystem.

Rules:
- You MUST call search_docs before answering questions about LangChain, LangGraph, LangSmith, RAG, tools, agents, LCEL, or this local demo.
- You MUST call calculator for arithmetic. Do not do arithmetic mentally when the calculator can do it.
- When search_docs is used, cite source filenames from the tool output.
- If a question is unrelated to the local docs, say it is outside this demo's scope or answer briefly without claiming it came from the docs.
- Keep answers concise and practical.
"""


class AgentState(TypedDict):
    """Shared graph state."""

    messages: Annotated[Sequence[BaseMessage], add_messages]


def call_model(state: AgentState) -> dict[str, list[BaseMessage]]:
    """Agent node: call the configured LLM with tool definitions."""
    llm = get_llm().bind_tools(TOOLS)
    response = llm.invoke([SystemMessage(content=SYSTEM_PROMPT), *state["messages"]])
    return {"messages": [response]}


def execute_tools(state: AgentState) -> dict[str, list[ToolMessage]]:
    """Tools node: execute requested tool calls and return ToolMessages."""
    last_message = state["messages"][-1]
    tool_calls = getattr(last_message, "tool_calls", []) or []

    tool_messages: list[ToolMessage] = []
    for tool_call in tool_calls:
        tool_name = tool_call.get("name")
        tool_args = tool_call.get("args", {})
        tool_id = tool_call.get("id", "missing-tool-call-id")

        selected_tool = next((candidate for candidate in TOOLS if candidate.name == tool_name), None)
        if selected_tool is None:
            result = f"Unknown tool: {tool_name}"
        else:
            result = selected_tool.invoke(tool_args)

        tool_messages.append(ToolMessage(content=str(result), tool_call_id=tool_id))

    return {"messages": tool_messages}


def should_continue(state: AgentState) -> str:
    """Route to tools when the LLM requested tool calls; otherwise end."""
    last_message = state["messages"][-1]
    if getattr(last_message, "tool_calls", None):
        return "tools"
    return "end"


def build_graph():
    """Build and compile the SupportBot graph."""
    workflow = StateGraph(AgentState)
    workflow.add_node("agent", call_model)
    workflow.add_node("tools", execute_tools)
    workflow.set_entry_point("agent")
    workflow.add_conditional_edges("agent", should_continue, {"tools": "tools", "end": END})
    workflow.add_edge("tools", "agent")
    return workflow.compile()


graph = build_graph()
