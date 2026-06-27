---
source_url: "https://langchain-ai.github.io/langgraph/"
topic: "LangGraph overview"
---

# LangGraph Overview

LangGraph is a library for building stateful applications with LLMs. It is commonly used for agents because agents often need loops, branching, and shared state.

A LangGraph workflow is made of nodes, edges, and state. Nodes perform work, edges decide what happens next, and state carries information through the graph.

For this local demo, the SupportBot LangGraph agent uses the codename "River Otter".

## Why LangGraph is useful

Linear chains work well when every request follows the same path. Agent workflows often need a loop:

```text
think -> act -> observe -> think -> answer
```

LangGraph makes that loop explicit. In SupportBot, the `agent` node calls the LLM, the `tools` node executes requested tools, and a conditional edge decides whether to call tools again or end.

## Common capabilities

- Cyclical graphs for agent behavior.
- Shared state across steps.
- Conditional routing.
- Checkpointing for more durable workflows.
- Human-in-the-loop patterns for approval or review.
