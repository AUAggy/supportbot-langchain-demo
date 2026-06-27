# SupportBot Writeup

This doc explains the design decisions behind SupportBot. It is a companion to the [README](../README.md); start there for setup, commands, and screenshots.

## Why this demo exists

A single LLM call is easy: `model.invoke(prompt)`. But it proves almost nothing about building real LLM applications.

Real applications need retrieval, tools, control flow, traces, and evals. SupportBot demonstrates each of those in one small project. It answers questions from local markdown files, delegates arithmetic to `numexpr`, and exposes every intermediate step through graph messages and the optional Streamlit UI.

## What each library does

**LangChain** provides the tool decorators, document loaders, text splitters, FAISS wrapper, and `ChatOpenAI` integration.

**LangGraph** runs the agent loop. The graph has two nodes and one conditional edge: the model decides what to do, tools execute, the model decides again, and the loop continues or stops.

**LangSmith** records every step as a trace entry when configured. A trace shows model calls, tool calls, retrieved chunks, latency, and token usage. The demo works without it.

## Why RAG is different from a direct model call

A direct model call follows this path:

```text
question -> model -> answer
```

A retrieval-backed answer follows this path:

```text
question -> model requests search_docs -> local docs are retrieved -> model answers with retrieved context
```

The difference matters because the answer can be grounded in a controlled corpus. That corpus can contain private, new, version-specific, or product-specific information that the model did not learn during training.

## The River Otter proof

One local doc includes a fact no model would know from training:

```text
For this local demo, the SupportBot LangGraph agent uses the codename "River Otter".
```

A reviewer asks:

```bash
python app.py "According to the local docs, what codename does the SupportBot LangGraph agent use?"
```

The answer `River Otter` with the source filename `data/docs/langgraph-overview.md` proves the agent retrieved local context. That is a stronger claim than answering a public question like "What is LangGraph?," which a base model already knows.

## Why tools matter

LLMs are unreliable at arithmetic. The `calculator` tool delegates math to `numexpr`, which gives deterministic results. The model chooses the tool; the tool does the math.

The `search_docs` tool serves a different purpose: it gives the model access to a controlled knowledge source and returns inspectable source filenames.

## Why LangGraph matters

Agent workflows are loops: decide, act, observe, decide again. LangGraph makes this control flow explicit as nodes and edges instead of ad hoc `while` loops.

SupportBot uses the smallest useful graph:

```text
agent -> tools -> agent -> END
```

The `eval.py` runner inspects the graph state directly to verify tool use, which is cleaner than guessing from the final answer text.

## Why traces and evals matter

Debugging an LLM app from the final answer alone is like debugging a web server from the response body alone. You need to see the intermediate steps.

LangSmith provides the trace view. The local `eval.py` runner checks tool use, source citation, numeric accuracy, and out-of-scope behavior from the actual graph messages.

## What this MVP deliberately excludes

- No Docker, API server, or deployment config.
- No web UI beyond the local Streamlit inspection wrapper.
- No authentication, rate limiting, or streaming.
- No durable conversation memory.
- No hosted vector database.

## What changes in production

A production version would add an API boundary, authentication, stricter input validation, larger document ingestion, better eval datasets, monitoring, rate limits, and a durable vector store such as pgvector, Pinecone, or Weaviate.

The MVP avoids those features intentionally. Its job is to demonstrate the core loop: retrieve context, use tools, control the workflow, trace the run, and evaluate behavior.
