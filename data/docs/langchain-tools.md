---
source_url: "https://python.langchain.com/docs/concepts/tools/"
topic: "LangChain tools"
---

# LangChain Tools

Tools are callable functions that an LLM can request during a run. A tool has a name, description, input schema, and function body.

Tools are useful when the model should delegate work to application code. Retrieval, search, database lookup, API calls, and arithmetic are common tool examples.

## Defining a tool

LangChain supports the `@tool` decorator.

```python
from langchain_core.tools import tool

@tool
def search_docs(query: str) -> str:
    """Search local documentation."""
    return "matching docs"
```

A chat model that supports tool calling can be bound to the tool list. The model can then request a tool call instead of answering directly.

```python
llm_with_tools = llm.bind_tools([search_docs])
```
