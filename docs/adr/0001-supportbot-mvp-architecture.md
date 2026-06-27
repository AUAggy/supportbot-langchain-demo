# ADR-0001: SupportBot MVP Architecture

## Status

Accepted

## Context

SupportBot is a local CLI demo for LangGraph, LangChain tools, local RAG retrieval, FAISS, and optional LangSmith tracing. The demo must run without hosted infrastructure and must not require OpenAI or Anthropic API keys. It should prove that an answer can be grounded in a local docs corpus instead of being only a direct LLM response.

## Decision

Build a small Python CLI application with these boundaries:

- OpenRouter as the default OpenAI-compatible chat provider.
- Venice.ai as a backup OpenAI-compatible chat provider.
- Local Hugging Face sentence-transformer embeddings.
- FAISS as the local in-memory vector store with disk cache at `data/faiss_index/`.
- LangGraph for the agent state machine.
- Two tools only: `search_docs` and `calculator`.
- LangSmith tracing as optional observability.
- Optional Streamlit UI as a local inspection wrapper.
- No Docker, production web app, API server, auth, streaming, hosted vector DB, or multi-turn memory in the MVP.

## Architecture diagram

```mermaid
graph TD
    CLI["CLI: app.py"] --> Graph["LangGraph StateGraph"]
    UI["Optional UI: ui.py Streamlit"] --> Graph
    Graph --> Agent["agent node"]
    Agent --> LLM["OpenRouter or Venice.ai via ChatOpenAI"]
    Agent --> Tools["tools node"]
    Tools --> Search["search_docs"]
    Tools --> Calc["calculator"]
    Search --> FAISS["FAISS index: data/faiss_index/"]
    FAISS --> Docs["Markdown docs: data/docs/"]
    Calc --> NumExpr["numexpr"]
    Graph -. optional .-> Smith["LangSmith traces"]
```

## Alternatives considered

- **OpenAI embeddings**: simpler provider alignment, but rejected because the MVP must not require an OpenAI account.
- **Pinecone, Weaviate, or pgvector**: useful in production, but rejected because the MVP must run with no hosted infrastructure.
- **Docker**: useful for reproducible deployment, but rejected for the MVP because a virtualenv is enough and Docker does not prove the LangChain ecosystem skills targeted here.
- **React or Next.js UI**: useful for a polished product, but rejected because it would add frontend build tooling and distract from LangGraph inspection. Streamlit is enough for a local visual wrapper.
- **Plain LangChain chain**: simpler, but rejected because the MVP must demonstrate LangGraph agent control flow with conditional looping.
- **Direct LLM answering only**: simpler, but rejected because the demo must prove retrieval, tool use, tracing, and evals.

## Consequences

Positive:

- Low-cost LLM usage through OpenRouter or Venice.ai without depending on DeepSeek as the primary provider.
- No OpenAI or Anthropic dependency.
- Local retrieval can be demonstrated with the `River Otter` proof query.
- The graph is small enough for reviewers to inspect quickly.
- LangSmith traces can show the difference between direct LLM calls and retrieval-backed answers.
- The optional Streamlit UI makes graph messages, tool calls, and sources visible without changing core app behavior.

Negative:

- Local embedding model download can make first setup slower.
- Venice model behavior depends on tool-calling support for the selected model.
- FAISS local cache loading must be treated as trusted local data only.
- The small docs corpus limits retrieval coverage.

## Non-functional requirements

- **Cost**: use low-cost chat providers and local embeddings.
- **Portability**: run with Python virtualenv on a local machine.
- **Observability**: trace graph steps when LangSmith is configured.
- **Safety**: avoid Python `eval`; use `numexpr` for arithmetic.
- **Simplicity**: keep the MVP CLI-first and avoid deployment infrastructure. The optional UI must remain a thin local wrapper.

## Review result

The architecture matches the source spec and avoids unnecessary infrastructure. The main implementation risk is provider-specific tool-calling behavior across OpenRouter and Venice.ai models. OpenRouter should remain the default path for the demo, with a model known to support tool calls.
