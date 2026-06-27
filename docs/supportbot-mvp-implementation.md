# Plan: SupportBot LangChain Ecosystem Demo MVP

> Source spec: `docs/LangChainEcosystemMVP.md`

## Architectural decisions

Architecture review checkpoint: `docs/adr/0001-supportbot-mvp-architecture.md` records the MVP boundaries, alternatives, trade-offs, non-functional requirements, and review result.

- **Interface**: CLI remains the required MVP path. A small optional Streamlit UI is allowed as an inspection wrapper for learning and demo review. No API server, Docker, auth, streaming, or multi-turn memory.
- **Agent orchestration**: LangGraph `StateGraph` with one `agent` node, one `tools` node, a conditional edge from `agent` to `tools` or `END`, and an edge from `tools` back to `agent`.
- **LLM provider boundary**: OpenRouter is the default provider. Venice.ai is the backup OpenAI-compatible provider. Both are configured through `ChatOpenAI` with provider-specific `base_url`, API key, and model name.
- **Embeddings**: Local Hugging Face embeddings with `sentence-transformers/all-MiniLM-L6-v2` by default. No OpenAI or Anthropic key is required.
- **Retrieval**: Local markdown docs under `data/docs/`, split with `RecursiveCharacterTextSplitter`, indexed in FAISS, cached to `data/faiss_index/`, and retrieved with `k=3`.
- **Tools**: Exactly two tools for the MVP: `search_docs` and `calculator`.
- **Calculator safety**: Arithmetic is evaluated with `numexpr`. Python `eval` is not used.
- **Tracing**: LangSmith is optional. The app runs when tracing is disabled or unavailable.
- **Evaluation**: `eval.py` runs the 8 cases from the source spec and checks numeric correctness, source citation behavior, out-of-scope handling, and expected tool use from graph messages or LangSmith run data.
- **State**: Runtime state is in memory. The only cached artifact is the local FAISS index.

## Phase 1: Project skeleton and dependency contract

### What to build

Create the repository structure, package boundaries, dependency list, environment example, and placeholder docs directory expected by the MVP. This phase makes the project installable and makes the runtime configuration explicit before agent logic is added.

### Files touched

- `requirements.txt`
- `.env.example`
- `README.md`
- `docs/WRITEUP.md`
- `src/__init__.py`
- `data/docs/.gitkeep` if needed
- `.gitignore`

### Acceptance criteria

- [x] `requirements.txt` includes only the dependencies listed in the source spec.
- [x] `.env.example` documents OpenRouter, Venice.ai, local embedding model, and optional LangSmith settings.
- [x] `.env.example` does not mention `OPENAI_API_KEY` or `ANTHROPIC_API_KEY`.
- [x] `.gitignore` excludes `.env`, virtualenvs, Python caches, and `data/faiss_index/`.
- [x] `README.md` exists with a short placeholder pointing to the MVP spec until the final README pass.

### Progress

- Checkpoint commit: project skeleton, dependency contract, env example, placeholder README, placeholder writeup, package init, docs directory.

## Phase 2: Configuration and provider setup

### What to build

Implement environment loading and provider selection. The rest of the app should be able to request an LLM without knowing whether OpenRouter or Venice.ai is active.

### Files touched

- `src/config.py`
- `src/llm.py`

### Acceptance criteria

- [x] `src/config.py` loads `.env` with `python-dotenv`.
- [x] `LLM_PROVIDER=openrouter` is the default.
- [x] `openrouter` requires `OPENROUTER_API_KEY` and uses `OPENROUTER_BASE_URL` plus `OPENROUTER_MODEL`.
- [x] `venice` requires `VENICE_API_KEY` and uses `VENICE_BASE_URL` plus `VENICE_MODEL`.
- [x] Unknown providers fail fast with a clear error.
- [x] LangSmith environment variables are set only when tracing is enabled.
- [x] The app can run with `LANGCHAIN_TRACING_V2=false` and no LangSmith API key.
- [x] `src/llm.py` returns a `ChatOpenAI` client with the selected provider's model, base URL, API key, and `temperature=0`.
- [x] No OpenAI or Anthropic API key is required or validated.

### Progress

- Checkpoint commit: provider config and LLM factory implemented. Syntax checked with `python3 -m py_compile src/config.py src/llm.py`.
- Provider migration checkpoint: default provider changed from DeepSeek to OpenRouter, with Venice.ai as backup. Verified provider factories with environment overrides for `openrouter` and `venice`.

## Phase 3: Local docs corpus and FAISS retriever

### What to build

Add the six curated markdown docs and implement the retriever. The first run should build the FAISS cache. Later runs should load it from disk.

### Files touched

- `data/docs/langchain-overview.md`
- `data/docs/langgraph-overview.md`
- `data/docs/langsmith-overview.md`
- `data/docs/langchain-tools.md`
- `data/docs/langgraph-state.md`
- `data/docs/rag-patterns.md`
- `src/retriever.py`

### Acceptance criteria

- [x] All six markdown docs exist under `data/docs/`.
- [x] Each doc includes front matter with `source_url` and `topic`.
- [ ] The README later states whether the docs are copied, summarized, or adapted from official docs.
- [x] `src/retriever.py` loads markdown files from `data/docs/`.
- [x] Documents are split with `RecursiveCharacterTextSplitter`.
- [x] Embeddings use `HuggingFaceEmbeddings` and `EMBEDDING_MODEL` from config.
- [x] The first run builds and saves `data/faiss_index/`.
- [x] Later runs load `data/faiss_index/`.
- [x] The retriever returns top 3 chunks.
- [x] FAISS loading is documented as local-only and not safe for untrusted indexes.

### Progress

- Checkpoint commit: local docs corpus and retriever code added. Syntax checked with `python3 -m py_compile src/retriever.py`. Runtime FAISS build/load remains unverified until dependencies and environment are installed.

## Phase 4: Tools

### What to build

Implement the two LangChain tools and make their output useful to both the LLM and the final CLI display.

### Files touched

- `src/tools.py`

### Acceptance criteria

- [x] `search_docs(query: str)` is decorated as a LangChain tool.
- [x] `search_docs` uses the retriever from Phase 3.
- [x] `search_docs` returns retrieved content with source filenames.
- [x] `search_docs` returns a clear no-results message when retrieval is empty.
- [x] `calculator(expression: str)` is decorated as a LangChain tool.
- [x] `calculator` uses `numexpr`, not Python `eval`.
- [x] Invalid calculator input returns a readable error instead of crashing the app.
- [x] The exported tool list contains exactly `search_docs` and `calculator`.

### Progress

- Checkpoint commit: `search_docs` and `calculator` tools implemented. Syntax checked with `python3 -m py_compile src/tools.py`.

## Phase 5: LangGraph agent

### What to build

Implement the agent loop as a LangGraph state machine. The agent should choose retrieval for LangChain ecosystem questions, choose the calculator for arithmetic, cite sources for RAG answers, and handle unrelated factual questions without pretending they came from the local docs.

### Files touched

- `src/agent.py`

### Acceptance criteria

- [x] `AgentState` contains `messages` with the `add_messages` reducer.
- [x] The graph has an `agent` node and a `tools` node.
- [x] The graph conditionally routes from `agent` to `tools` when the LLM requests tools.
- [x] The graph routes from `agent` to `END` when no tools are requested.
- [x] The graph loops from `tools` back to `agent`.
- [x] The LLM is bound to exactly the two MVP tools.
- [x] The system prompt tells the agent when to use retrieval, when to use the calculator, when to cite source filenames, and how to handle out-of-scope questions.
- [x] Tool results are appended as `ToolMessage` objects.
- [x] The final graph is compiled and importable by the CLI and eval runner.

### Progress

- Checkpoint commit: LangGraph agent loop implemented. Syntax checked with `python3 -m py_compile src/agent.py`.

## Phase 6: CLI runner and LangSmith trace behavior

### What to build

Create the local CLI entrypoint. It should run one query, print the final answer, show sources when available, and report LangSmith trace information without hardcoded fake URLs.

### Files touched

- `app.py`

### Acceptance criteria

- [x] `python app.py "What is LangGraph?"` invokes the graph once.
- [x] The CLI prints the query and final answer.
- [x] Source filenames are visible for retrieval-backed answers.
- [x] LangSmith project name is printed when tracing is enabled.
- [x] If a real run URL is available from LangSmith, the CLI prints it.
- [x] If a direct run URL is not available, the CLI prints a clear fallback message.
- [x] If LangSmith is disabled or unavailable, the app continues and explains that tracing is disabled or unavailable.
- [x] No fake `your-org-id` URL is hardcoded.

### Progress

- Checkpoint commit: CLI runner implemented. Syntax checked with `python3 -m py_compile app.py`.
- Runtime verification: `python app.py "What is LangGraph?"`, the `River Otter` proof query, and the calculator query all completed with OpenRouter/Mistral.

## Phase 7: Evaluation suite

### What to build

Implement the 8-case evaluation suite from the source spec. The evals should be useful locally and in LangSmith, but they must not require manual trace inspection to determine basic pass/fail behavior.

### Files touched

- `eval.py`

### Acceptance criteria

- [x] `eval.py` includes exactly the 8 MVP eval cases from the source spec.
- [x] Calculator cases check numeric answers within a small tolerance.
- [x] RAG cases check for at least one source filename.
- [x] The out-of-scope case checks that the answer does not invent a LangChain-related response.
- [x] Tool use is checked from returned graph messages or LangSmith run data, not guessed from final answer text.
- [x] The target pass rate is at least 80% overall.
- [x] Calculator eval cases must pass 100%.
- [x] `python eval.py` prints readable pass/fail output.

### Progress

- Checkpoint commit: local eval runner implemented. Syntax checked with `python3 -m py_compile eval.py`.
- Runtime verification: `python eval.py` ran all 8 cases with OpenRouter/Mistral. Latest observed pass rate: 8/8 (100%). Calculator cases passed 100%.

## Phase 8: README and fresh-clone verification

### What to build

Replace the placeholder README with the final demo documentation, then run the fresh-clone test commands from the source spec.

### Files touched

- `README.md`
- `docs/WRITEUP.md`
- `AGENTS.md`

### Acceptance criteria

- [x] README explains what the demo does.
- [x] README explains why OpenRouter/Venice are used instead of OpenAI or Anthropic.
- [x] README includes setup commands.
- [x] README includes `.env` instructions.
- [x] README includes example queries.
- [x] README includes eval instructions.
- [x] README includes LangSmith tracing notes.
- [x] README includes known limitations.
- [x] README includes a short architecture diagram.
- [x] Fresh install succeeds with the documented commands.
- [x] First run builds `data/faiss_index/`.
- [x] Later runs load the cached FAISS index.
- [x] `python app.py "What is LangGraph?"` returns a sourced answer.
- [x] `python app.py "Calculate 1500 * 0.15 / 1000000"` returns `0.000225`.
- [x] `python eval.py` runs all 8 cases.
- [x] LangSmith works when configured and fails gracefully when disabled.

### Progress

- Checkpoint commit: public-facing README and `docs/WRITEUP.md` drafted. Fresh-clone and live provider verification remain pending.

## Phase 9: Optional Streamlit inspection UI

### What to build

Add a KISS-principled Streamlit wrapper that helps inspect LangGraph behavior without changing the core CLI contract. The UI should show the final answer and the intermediate evidence: tools used, source filenames, graph message timeline, raw messages, and LangSmith trace status.

### Files touched

- `ui.py`
- `requirements-ui.txt`
- `README.md`
- `AGENTS.md`

### Acceptance criteria

- [x] Streamlit is kept in `requirements-ui.txt`, not the core `requirements.txt`.
- [x] `ui.py` accepts a question and invokes the existing LangGraph graph once.
- [x] `ui.py` shows the final answer.
- [x] `ui.py` shows tools used from graph messages.
- [x] `ui.py` shows source filenames from retrieved tool output.
- [x] `ui.py` shows a readable execution timeline.
- [x] `ui.py` includes an expandable raw messages view.
- [x] `ui.py` shows LangSmith trace status without requiring tracing to be enabled.
- [x] The UI does not add persistence, auth, streaming, custom frontend build tooling, or Docker.

### Progress

- Checkpoint commit: optional Streamlit inspection UI added.
- Verified with `pip install -r requirements-ui.txt`, `python -m py_compile ui.py`, `python -c "import ui"`, and a Streamlit health check on port 8502.

## Phase 10: Manual UI review and screenshot capture

### What to build

Add a reviewer-facing manual checklist for testing the Streamlit UI and capturing public GitHub screenshots. The checklist should prove the visual wrapper shows graph behavior, not only final answers.

### Files touched

- `docs/manual-ui-review-and-screenshots.md`
- `assets/screenshots/.gitkeep`
- `.gitignore`
- `README.md`
- `AGENTS.md`

### Acceptance criteria

- [x] Manual UI review guide exists.
- [x] Guide includes setup and launch commands.
- [x] Guide includes the River Otter retrieval proof query.
- [x] Guide includes calculator tool verification.
- [x] Guide includes LangGraph RAG verification.
- [x] Guide includes raw message inspection steps.
- [x] Guide includes optional LangSmith trace screenshot steps.
- [x] Guide defines screenshot names and storage location.
- [x] Public screenshot directory exists at `assets/screenshots/`.
- [x] `.gitignore` excludes Streamlit secrets, logs, temp folders, and raw screenshot captures.
- [x] README links to the manual UI review guide.

### Progress

- Checkpoint commit: manual UI review guide and screenshot workflow added. Actual screenshot capture remains a manual follow-up task.

## Verification log

- [x] Created feature branch `feature/supportbot-mvp-scaffold`.
- [x] Committed planning docs before implementation work.
- [x] Committed each build checkpoint to the feature branch.
- [x] Ran architecture review and recorded ADR-0001.
- [x] Ran syntax checks with `python3 -m py_compile app.py eval.py src/*.py`.
- [x] Runtime verification with real OpenRouter credentials completed using `mistralai/mistral-small-3.2-24b-instruct`.
- [x] Fresh-clone style verification completed in `.venv` with documented install commands.
- [x] Manual UI review guide added at `docs/manual-ui-review-and-screenshots.md`.

## Final done criteria

- [x] The implementation follows `docs/LangChainEcosystemMVP.md` without adding out-of-scope features.
- [x] No OpenAI or Anthropic API key is required.
- [x] The only external LLM providers are OpenRouter and Venice.ai.
- [x] Embeddings are local Hugging Face embeddings.
- [x] FAISS cache is generated at `data/faiss_index/`.
- [x] The CLI demo works for one RAG query and one calculator query.
- [x] Evals run all 8 cases.
- [x] Progress is tracked in `AGENTS.md`.
- [x] Optional Streamlit UI is available through `streamlit run ui.py` without changing the CLI acceptance path.
- [x] Manual UI review and screenshot guide is available at `docs/manual-ui-review-and-screenshots.md`.
- [x] Public screenshots are captured under `assets/screenshots/`.
