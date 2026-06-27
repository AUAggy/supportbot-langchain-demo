"""Local eval runner for SupportBot."""

from __future__ import annotations

import math
import re
from dataclasses import dataclass
from typing import Any

from langchain_core.messages import BaseMessage, HumanMessage

from app import extract_sources
from src.agent import graph

NUMBER_RE = re.compile(r"[-+]?\d*\.?\d+(?:[eE][-+]?\d+)?")


@dataclass(frozen=True)
class EvalCase:
    question: str
    expected_tools: tuple[str, ...]
    kind: str
    expected_number: float | None = None
    required_text: tuple[str, ...] = ()


EVAL_CASES: list[EvalCase] = [
    EvalCase(
        question="What is LangGraph and how is it different from LangChain?",
        expected_tools=("search_docs",),
        kind="rag",
        required_text=("LangGraph", "LangChain"),
    ),
    EvalCase(
        question="How do I create a tool in LangChain?",
        expected_tools=("search_docs",),
        kind="rag",
        required_text=("@tool",),
    ),
    EvalCase(
        question="Calculate 1500 * 0.15 / 1000000.",
        expected_tools=("calculator",),
        kind="numeric",
        expected_number=0.000225,
    ),
    EvalCase(
        question="If I use 1,500,000 input tokens at $0.15 per 1M input tokens, what is the cost?",
        expected_tools=("calculator",),
        kind="numeric",
        expected_number=0.225,
    ),
    EvalCase(
        question="What's the capital of France?",
        expected_tools=(),
        kind="out_of_scope",
    ),
    EvalCase(
        question="Summarize LangSmith tracing and evaluation features.",
        expected_tools=("search_docs",),
        kind="rag",
        required_text=("LangSmith",),
    ),
    EvalCase(
        question="Evaluate (45 * 67) / 3.5.",
        expected_tools=("calculator",),
        kind="numeric",
        expected_number=861.4285714285714,
    ),
    EvalCase(
        question="What is LCEL?",
        expected_tools=("search_docs",),
        kind="rag",
        required_text=("LCEL",),
    ),
]


def tool_names_from_messages(messages: list[BaseMessage]) -> list[str]:
    names: list[str] = []
    for message in messages:
        for tool_call in getattr(message, "tool_calls", []) or []:
            name = tool_call.get("name")
            if name:
                names.append(name)
    return names


def numbers_from_text(text: str) -> list[float]:
    numbers: list[float] = []
    for match in NUMBER_RE.findall(text.replace(",", "")):
        try:
            numbers.append(float(match))
        except ValueError:
            continue
    return numbers


def has_expected_number(answer: str, expected: float, tolerance: float = 1e-2) -> bool:
    return any(math.isclose(number, expected, rel_tol=tolerance, abs_tol=tolerance) for number in numbers_from_text(answer))


def run_case(case: EvalCase) -> dict[str, Any]:
    final_state = graph.invoke({"messages": [HumanMessage(content=case.question)]})
    messages = final_state["messages"]
    answer = str(messages[-1].content)
    used_tools = tool_names_from_messages(messages)
    sources = extract_sources(messages)

    checks: list[tuple[str, bool]] = []

    for expected_tool in case.expected_tools:
        checks.append((f"used tool {expected_tool}", expected_tool in used_tools))

    if case.kind == "rag":
        checks.append(("has source filename", bool(sources)))
        for text in case.required_text:
            checks.append((f"mentions {text}", text.lower() in answer.lower()))

    if case.kind == "numeric" and case.expected_number is not None:
        checks.append((f"matches {case.expected_number}", has_expected_number(answer, case.expected_number)))

    if case.kind == "out_of_scope":
        lower_answer = answer.lower()
        does_not_fake_docs = not sources and "source:" not in lower_answer
        handles_scope = any(phrase in lower_answer for phrase in ["outside", "scope", "not covered", "capital of france is paris", "paris"])
        checks.append(("does not fake local docs", does_not_fake_docs))
        checks.append(("handles out of scope", handles_scope))

    passed = all(result for _, result in checks)
    return {
        "question": case.question,
        "passed": passed,
        "checks": checks,
        "used_tools": used_tools,
        "sources": sources,
        "answer": answer,
    }


def main() -> int:
    results = [run_case(case) for case in EVAL_CASES]
    passed_count = sum(1 for result in results if result["passed"])

    for index, result in enumerate(results, start=1):
        status = "PASS" if result["passed"] else "FAIL"
        print(f"[{status}] {index}. {result['question']}")
        print(f"  tools: {result['used_tools']}")
        print(f"  sources: {result['sources']}")
        for label, passed in result["checks"]:
            marker = "ok" if passed else "missing"
            print(f"  - {marker}: {label}")
        print()

    pass_rate = passed_count / len(results)
    print(f"Passed {passed_count}/{len(results)} ({pass_rate:.0%})")
    return 0 if pass_rate >= 0.8 else 1


if __name__ == "__main__":
    raise SystemExit(main())
