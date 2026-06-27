---
source_url: "https://python.langchain.com/docs/introduction/"
topic: "LangChain overview"
---

# LangChain Overview

LangChain is a framework for building applications powered by large language models. It provides standard interfaces for chat models, prompts, output parsers, retrievers, vector stores, tools, and agents.

LangChain is useful when an application needs more than one direct model call. Common examples include retrieval-augmented generation, tool use, structured output, and workflows that combine model calls with application code.

## Core pieces

- Model integrations wrap chat and completion providers behind a common interface.
- Prompt templates make model inputs repeatable.
- Output parsers turn model text into application-friendly structures.
- Retrievers fetch external context for a user question.
- Tools let a model request deterministic application actions.

## LCEL

LangChain Expression Language, or LCEL, is a way to compose steps with the `|` operator. A simple chain can connect a prompt, a model, and an output parser.

```python
chain = prompt | llm | output_parser
```
