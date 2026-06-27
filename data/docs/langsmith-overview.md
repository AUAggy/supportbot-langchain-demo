---
source_url: "https://docs.smith.langchain.com/"
topic: "LangSmith overview"
---

# LangSmith Overview

LangSmith is a platform for tracing, debugging, evaluating, and monitoring LLM applications. It records the steps inside an LLM application so developers can inspect what happened.

For an agent or RAG system, a trace can show the original user input, model calls, tool calls, retrieved documents, outputs, latency, and token usage.

## Why tracing matters

LLM applications can fail in ways that are hard to see from the final answer alone. LangSmith makes intermediate behavior visible. In SupportBot, a reviewer should be able to see whether the agent called `search_docs`, what chunks FAISS returned, and how the final answer was produced.

## Evaluation

LangSmith can run datasets through an application and compare outputs with evaluators. Evals can check correctness, faithfulness, relevance, and custom criteria.
