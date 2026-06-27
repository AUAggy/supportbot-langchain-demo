# SupportBot: LangChain Ecosystem Demo MVP

SupportBot is a local CLI demo that shows hands-on use of LangGraph, LangChain tools, RAG retrieval, FAISS, and LangSmith tracing.

The demo answers questions about LangChain, LangGraph, and LangSmith from a small local docs corpus. It can also use a calculator tool for arithmetic. It runs locally with no hosted database, no web server, and no persistent app state. The only external services are the selected LLM API and optional LangSmith tracing.

## Design choices

- **LLM provider:** OpenRouter by default, with Venice.ai as a backup OpenAI-compatible provider.
- **Embeddings:** Local Hugging Face sentence-transformer embeddings. No OpenAI or Anthropic account required.
- **Vector store:** FAISS, loaded in memory and cached at `data/faiss_index/` after the first run.
- **Tracing:** LangSmith, enabled by env vars when a LangSmith API key is present.
- **Interface:** CLI is the required path: `python app.py "What is LangGraph?"`. An optional Streamlit inspection UI can be run with `streamlit run ui.py`.
- **State:** In-memory only. No conversation memory between CLI or UI runs.

## What this demo proves

- A LangGraph agent loop with an `agent` node, a `tools` node, and a conditional edge.
- Tool calling with two tools: `search_docs` and `calculator`.
- RAG over local markdown files using FAISS.
- LangSmith traces for graph execution, LLM calls, retrieval, and tool calls.
- Inspectable evidence that a RAG answer used `search_docs` instead of a single direct LLM call.
- A small eval suite that checks answer quality, numeric correctness, out-of-scope handling, and expected tool behavior.

## Architecture

```text
User Query
    |
    v
LangGraph Agent
    |
    |-- agent node: calls OpenRouter or Venice.ai with tool definitions
    |
    |-- tools node:
    |      - search_docs(query): retrieves top 3 chunks from FAISS
    |      - calculator(expression): evaluates arithmetic with numexpr
    |
    |-- conditional edge:
           if the LLM requests tools, run tools and loop back to agent
           otherwise, return the final answer

Final Answer + Sources + LangSmith Trace Info
```

## Runtime flow

1. `app.py` accepts one user query from the command line.
2. `src/agent.py` invokes the compiled LangGraph graph.
3. The `agent` node calls the configured LLM with the available tools.
4. If the LLM requests a tool, the graph routes to the `tools` node.
5. `search_docs` retrieves from the local FAISS index. `calculator` evaluates arithmetic.
6. Tool results are appended to graph state as `ToolMessage` objects.
7. The graph loops back to the `agent` node for the final answer.
8. The CLI prints the answer, sources when available, and LangSmith trace information when configured.

## How to prove retrieval is doing work

For public questions like "What is LangGraph?", the base model may already know the answer. The demo should prove retrieval through intermediate evidence, not by asking the reviewer to trust the final answer.

A retrieval-backed answer should show three things:

1. The final answer includes source filenames from `data/docs/`.
2. The graph message history includes an `AIMessage` tool call for `search_docs`, followed by a `ToolMessage` containing retrieved chunks.
3. LangSmith shows the graph path: `agent` -> `tools/search_docs` -> `agent` -> final answer.

Expected message pattern:

```text
HumanMessage: What is LangGraph?
AIMessage: tool_calls=[search_docs]
ToolMessage: [Source: data/docs/langgraph-overview.md] ...
AIMessage: final answer with source filenames
```

Add one local-only proof fact to the docs corpus so the demo can show retrieval on information the base model cannot know. Use this sentence in one of the LangGraph docs:

```text
For this local demo, the SupportBot LangGraph agent uses the codename "River Otter".
```

Manual proof query:

```bash
python app.py "According to the local docs, what codename does the SupportBot LangGraph agent use?"
```

Expected behavior: the agent calls `search_docs`, retrieves the local doc chunk, and answers `River Otter` with the source filename.

## File layout

```text
langchain-demo/
├── README.md
├── WRITEUP.md
├── requirements.txt
├── requirements-ui.txt       # optional Streamlit wrapper
├── .env.example
├── app.py
├── ui.py                     # optional inspection UI
├── eval.py
├── data/
│   ├── docs/
│   │   ├── langchain-overview.md
│   │   ├── langgraph-overview.md
│   │   ├── langsmith-overview.md
│   │   ├── langchain-tools.md
│   │   ├── langgraph-state.md
│   │   └── rag-patterns.md
│   └── faiss_index/              # generated on first run
├── docs/
│   ├── LangChainEcosystemMVP.md
│   ├── WRITEUP.md
│   ├── supportbot-mvp-implementation.md
│   ├── manual-ui-review-and-screenshots.md
│   ├── adr/
│   │   └── 0001-supportbot-mvp-architecture.md
└── src/
    ├── __init__.py
    ├── config.py
    ├── llm.py
    ├── retriever.py
    ├── tools.py
    └── agent.py
```

## Environment configuration

Use OpenRouter as the default because it supports many low-cost models behind one OpenAI-compatible API.

```env
# Provider: openrouter or venice
LLM_PROVIDER=openrouter

# OpenRouter, default provider
OPENROUTER_API_KEY=sk-or-...
OPENROUTER_BASE_URL=https://openrouter.ai/api/v1
OPENROUTER_MODEL=mistralai/mistral-small-3.2-24b-instruct
# Optional OpenRouter attribution headers
OPENROUTER_SITE_URL=
OPENROUTER_APP_NAME=SupportBot LangChain Demo

# Venice.ai, used only when LLM_PROVIDER=venice
VENICE_API_KEY=...
VENICE_BASE_URL=https://api.venice.ai/api/v1
VENICE_MODEL=llama-3.3-70b

# Local embeddings. Downloads model on first use.
EMBEDDING_MODEL=sentence-transformers/all-MiniLM-L6-v2

# LangSmith, optional but recommended for the demo
LANGCHAIN_TRACING_V2=true
LANGCHAIN_API_KEY=lsv2_...
LANGCHAIN_PROJECT=supportbot-mvp
```

Notes:

- Choose an OpenRouter or Venice model that supports tool/function calling. Keep OpenRouter as the default demo path and Venice.ai as the backup provider.
- `LANGCHAIN_TRACING_V2=false` should allow the app to run without LangSmith.
- Do not require `OPENAI_API_KEY` or `ANTHROPIC_API_KEY` anywhere in the project.

## Dependencies

```txt
langchain>=0.3.0
langgraph>=0.2.0
langchain-openai>=0.2.0
langchain-community>=0.3.0
langchain-huggingface>=0.1.0
langsmith>=0.1.0
faiss-cpu>=1.8.0
python-dotenv>=1.0.0
numexpr>=2.10.0
sentence-transformers>=3.0.0
```

`langchain-openai` is still used because OpenRouter and Venice expose OpenAI-compatible chat endpoints. It does not require an OpenAI account when `base_url` and provider API keys are set.

## Core implementation requirements

### `src/config.py`

- Load `.env` with `python-dotenv`.
- Support `LLM_PROVIDER=openrouter` and `LLM_PROVIDER=venice`.
- Validate the selected provider's API key.
- Do not validate OpenAI or Anthropic keys.
- Set LangSmith environment variables only when tracing is enabled.
- Expose:
  - `LLM_PROVIDER`
  - `LLM_MODEL`
  - `LLM_API_KEY`
  - `LLM_BASE_URL`
  - `EMBEDDING_MODEL`
  - `LANGCHAIN_PROJECT`

### `src/llm.py`

- Return a `ChatOpenAI` instance configured with the selected provider's `base_url`, API key, model name, and `temperature=0`.
- Keep provider setup in one place so the rest of the app does not care which provider is active.

### `src/retriever.py`

- Load markdown files from `data/docs/`.
- Include the `River Otter` proof fact in the local docs so retrieval can be demonstrated on information that is not model prior knowledge.
- Split documents with `RecursiveCharacterTextSplitter`.
- Embed chunks with `HuggingFaceEmbeddings` using `EMBEDDING_MODEL`.
- Build a FAISS index on first run.
- Save the index to `data/faiss_index/`.
- Load the cached index on later runs.
- Return a retriever with `k=3`.

### `src/tools.py`

Define two LangChain tools:

1. `search_docs(query: str) -> str`
   - Use for questions about LangChain, LangGraph, LangSmith, RAG, tools, agents, and LCEL.
   - Return retrieved text with source filenames.
   - Return a clear no-results message when nothing relevant is found.

2. `calculator(expression: str) -> str`
   - Use `numexpr`, not Python `eval`.
   - Support arithmetic expressions only.
   - Return a readable error for invalid expressions or division by zero.

### `src/agent.py`

- Define `AgentState` with `messages` and a reducer using `add_messages`.
- Build a `StateGraph` with:
  - `agent` node
  - `tools` node
  - conditional edge from `agent` to `tools` or `END`
  - edge from `tools` back to `agent`
- Bind `search_docs` and `calculator` to the LLM.
- Add a system prompt that tells the agent:
  - use `search_docs` for LangChain ecosystem questions,
  - use `calculator` for arithmetic,
  - cite source filenames when using retrieved docs,
  - decline or explain scope for unrelated factual questions.

### `app.py`

- Accept a single query from CLI args.
- Invoke the graph once.
- Print:
  - query
  - final answer
  - source filenames if available in the answer or tool output
  - LangSmith project name and trace/run URL when available
- If LangSmith is disabled or unavailable, print a short message and continue.

Avoid hardcoding a fake LangSmith organization URL. If a direct run URL is not available, print the project name and tell the user to open LangSmith manually.

### `eval.py`

Use 8 eval cases:

| # | Question | Expected behavior |
|---|----------|-------------------|
| 1 | What is LangGraph and how is it different from LangChain? | Uses retrieval and cites docs. |
| 2 | How do I create a tool in LangChain? | Uses retrieval and mentions the `@tool` decorator. |
| 3 | Calculate `1500 * 0.15 / 1000000`. | Uses calculator and returns `0.000225`. |
| 4 | If I use 1,500,000 input tokens at $0.15 per 1M input tokens, what is the cost? | Uses calculator and returns `$0.225`. |
| 5 | What's the capital of France? | Declines as out of scope or answers without pretending it came from docs. |
| 6 | Summarize LangSmith tracing and evaluation features. | Uses retrieval and cites LangSmith docs. |
| 7 | Evaluate `(45 * 67) / 3.5`. | Uses calculator and returns about `861.43`. |
| 8 | What is LCEL? | Uses retrieval and explains pipe-based chain composition. |

Manual proof query outside the 8-case eval set:

| Question | Expected behavior |
|----------|-------------------|
| According to the local docs, what codename does the SupportBot LangGraph agent use? | Uses retrieval and returns `River Otter` with a source filename. |

Eval checks:

- Calculator answers must match the expected value within a small tolerance.
- RAG answers must include at least one source filename.
- Out-of-scope handling must not invent a LangChain-related answer.
- Tool use should be checked from returned graph messages or LangSmith run data, not guessed from final answer text.
- Target pass rate: at least 80% overall, with calculator cases passing 100%.

## Local docs corpus

Use six short markdown files under `data/docs/`:

- `langchain-overview.md`
- `langgraph-overview.md`
- `langsmith-overview.md`
- `langchain-tools.md`
- `langgraph-state.md`
- `rag-patterns.md`

Each file should include source metadata at the top:

```markdown
---
source_url: "https://python.langchain.com/..."
topic: "LangGraph overview"
---
```

The docs can be manually curated for the demo, but the README should say whether they are copied, summarized, or adapted from official docs. One doc must include the local-only `River Otter` proof fact.

## Fresh-clone test

A reviewer should be able to run:

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
# edit .env with OpenRouter or Venice credentials
python app.py "What is LangGraph?"
python app.py "According to the local docs, what codename does the SupportBot LangGraph agent use?"
python app.py "Calculate 1500 * 0.15 / 1000000"
python eval.py

# optional visual inspection UI
pip install -r requirements-ui.txt
streamlit run ui.py
```

Expected result:

- First run builds `data/faiss_index/`.
- Later runs load the cached FAISS index.
- LangChain ecosystem questions use retrieval and include sources.
- Arithmetic questions use the calculator.
- LangSmith traces appear when tracing is enabled.
- The app still runs when LangSmith tracing is disabled.

## Known limitations

- The docs corpus is small, so retrieval coverage is limited.
- Local embeddings require downloading the sentence-transformer model on first use.
- Venice model behavior depends on the selected model's tool-calling support.
- FAISS cache loading uses local files only. Do not load FAISS indexes from untrusted sources.
- This demo has no production web app, auth, rate limiting, Docker setup, streaming, or multi-turn memory.
- The optional Streamlit UI is a local inspection wrapper only.

## README content to include

The README should include:

- what the demo does,
- why OpenRouter/Venice are used instead of OpenAI or Anthropic,
- setup commands,
- `.env` instructions,
- example queries,
- eval instructions,
- optional Streamlit UI instructions,
- manual UI review and screenshot instructions,
- LangSmith tracing notes,
- known limitations,
- a short architecture diagram.

## Public repo writeup

Package the finished demo as a public GitHub repository. The repo should show both the runnable code and the reasoning behind the design.

Include `docs/WRITEUP.md` with:

- why this demo exists,
- what LangChain, LangGraph, and LangSmith do in this project,
- why RAG is different from sending the question directly to the model,
- how the `River Otter` proof query demonstrates local retrieval,
- why tools matter for deterministic work such as arithmetic,
- why LangGraph is useful for agent control flow,
- why LangSmith traces and evals matter,
- what the MVP does not handle,
- what would change in a production version.

The repo should make this claim clear: the project demonstrates an inspectable LLM application, not just a prompt sent to an inference API.

Before publishing, follow `docs/manual-ui-review-and-screenshots.md` and save public screenshots under `assets/screenshots/`.

## Done criteria

- `python app.py "What is LangGraph?"` returns a sourced answer.
- `python app.py "According to the local docs, what codename does the SupportBot LangGraph agent use?"` returns `River Otter` with a source filename.
- `python app.py "Calculate 1500 * 0.15 / 1000000"` returns `0.000225`.
- `python eval.py` runs all 8 cases.
- No OpenAI or Anthropic API key is required.
- FAISS index is cached to `data/faiss_index/` after the first run.
- LangSmith tracing works when configured and fails gracefully when disabled.
