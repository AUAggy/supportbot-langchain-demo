---
source_url: "https://langchain-ai.github.io/langgraph/concepts/low_level/"
topic: "LangGraph state management"
---

# LangGraph State Management

State is the shared data structure that moves through a LangGraph graph. Nodes read state and return updates. Reducers define how updates are merged back into state.

For chat agents, the state often contains a `messages` field. LangGraph provides `add_messages` as a reducer for appending new messages to the existing list.

```python
from typing import Annotated, TypedDict
from langchain_core.messages import BaseMessage
from langgraph.graph import add_messages

class AgentState(TypedDict):
    messages: Annotated[list[BaseMessage], add_messages]
```

In SupportBot, the graph state stores the user message, model responses, tool calls, tool results, and final answer. This lets evals inspect whether `search_docs` or `calculator` was actually used.
