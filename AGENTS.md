# AGENTS.md

This file tracks implementation progress for the SupportBot LangChain Ecosystem Demo MVP.

Source spec: `docs/LangChainEcosystemMVP.md`
Implementation plan: `docs/supportbot-mvp-implementation.md`

## Ground rules

- Follow `docs/LangChainEcosystemMVP.md` strictly.
- Do not add out-of-scope features: API server, Docker, auth, streaming, multi-turn memory, persistent app state, hosted vector databases, or frontend build tooling.
- A small optional Streamlit web GUI is allowed only as an inspection wrapper. The CLI remains the required MVP path.
- Use OpenRouter by default.
- Support Venice.ai as a backup OpenAI-compatible provider.
- Do not require OpenAI or Anthropic API keys.
- Use local Hugging Face embeddings.
- Use FAISS locally and cache the index at `data/faiss_index/`.
- Use `numexpr` for calculator math. Do not use Python `eval`.
- Keep LangSmith optional. The app must run when tracing is disabled.
- Keep the demo CLI-first: `python app.py "What is LangGraph?"`.
- Include a local-only proof fact, `River Otter`, so the demo can prove retrieval beyond model prior knowledge.
- Prepare the project for a public GitHub repo with a README and `docs/WRITEUP.md`.

## Architecture verification

- [x] Create architecture review ADR at `docs/adr/0001-supportbot-mvp-architecture.md`.
- [x] Confirm the MVP stays CLI-only and does not require Docker or hosted infrastructure.
- [x] Confirm OpenRouter/Venice are the only LLM provider targets.
- [x] Remove DeepSeek from provider targets because of sovereignty concerns.
- [x] Confirm local Hugging Face embeddings avoid OpenAI and Anthropic requirements.
- [x] Record provider tool-calling support as the main design risk.

## Progress tracker

### Phase 1: Project skeleton and dependency contract

- [x] Create `requirements.txt` with spec-approved dependencies.
- [x] Create `.env.example` for OpenRouter, Venice.ai, local embeddings, and optional LangSmith.
- [x] Create `.gitignore` for `.env`, virtualenvs, Python caches, and `data/faiss_index/`.
- [x] Create `src/__init__.py`.
- [x] Add placeholder `README.md` or final README.
- [x] Create `data/docs/`.

### Phase 2: Configuration and provider setup

- [x] Implement `src/config.py`.
- [x] Implement `src/llm.py`.
- [x] Validate selected provider API key only.
- [x] Default to `LLM_PROVIDER=openrouter`.
- [x] Support `LLM_PROVIDER=venice`.
- [x] Confirm no OpenAI or Anthropic key is required.
- [x] Confirm app can run with `LANGCHAIN_TRACING_V2=false` and no LangSmith key.

### Phase 3: Local docs corpus and FAISS retriever

- [x] Add `data/docs/langchain-overview.md`.
- [x] Add `data/docs/langgraph-overview.md`.
- [x] Add `data/docs/langsmith-overview.md`.
- [x] Add `data/docs/langchain-tools.md`.
- [x] Add `data/docs/langgraph-state.md`.
- [x] Add `data/docs/rag-patterns.md`.
- [x] Include `source_url` and `topic` front matter in each doc.
- [x] Add the `River Otter` local-only proof fact to one LangGraph doc.
- [x] Implement `src/retriever.py`.
- [x] Verify first run builds `data/faiss_index/`.
- [x] Verify later runs load the cached index.

### Phase 4: Tools

- [x] Implement `search_docs(query: str)`.
- [x] Include source filenames in retrieval output.
- [x] Return a clear no-results message when retrieval is empty.
- [x] Implement `calculator(expression: str)` with `numexpr`.
- [x] Return readable calculator errors.
- [x] Export exactly two tools: `search_docs` and `calculator`.

### Phase 5: LangGraph agent

- [x] Implement `AgentState` with `messages` and `add_messages`.
- [x] Add `agent` node.
- [x] Add `tools` node.
- [x] Add conditional edge from `agent` to `tools` or `END`.
- [x] Add edge from `tools` back to `agent`.
- [x] Bind the two MVP tools to the LLM.
- [x] Add system prompt with retrieval, calculator, citation, and out-of-scope instructions.
- [x] Compile graph for CLI and eval use.

### Phase 6: CLI runner and LangSmith trace behavior

- [x] Implement `app.py`.
- [x] Accept one query from CLI args.
- [x] Print query and final answer.
- [x] Show source filenames for retrieval-backed answers.
- [x] Print LangSmith project or trace info when configured.
- [x] Avoid hardcoded fake LangSmith URLs.
- [x] Continue cleanly when LangSmith is disabled or unavailable.

### Phase 7: Evaluation suite

- [x] Implement `eval.py` with exactly 8 cases.
- [x] Check calculator outputs within tolerance.
- [x] Check RAG answers include at least one source filename.
- [x] Check out-of-scope behavior.
- [x] Check tool use from graph messages or LangSmith run data.
- [x] Keep the `River Otter` proof query available as a manual verification outside the 8-case eval set.
- [x] Print readable pass/fail output.
- [x] Confirm target pass rate is at least 80% overall.
- [x] Confirm calculator cases pass 100%.

### Phase 8: README and fresh-clone verification

- [x] Finalize README.
- [x] Explain what the demo does.
- [x] Explain why OpenRouter/Venice are used instead of OpenAI or Anthropic.
- [x] Include setup commands.
- [x] Include `.env` instructions.
- [x] Include example queries.
- [x] Include eval instructions.
- [x] Include LangSmith tracing notes.
- [x] Include known limitations.
- [x] Include a short architecture diagram.
- [x] Create `docs/WRITEUP.md`.
- [x] Explain why RAG is different from sending a question directly to the model.
- [x] Explain how the `River Otter` proof query demonstrates local retrieval.
- [x] Explain what LangChain, LangGraph, and LangSmith each prove in this demo.
- [x] Explain production alternatives and limitations.
- [x] Prepare the repo for public GitHub presentation.
- [x] Run fresh-clone test commands.

### Phase 9: Optional Streamlit inspection UI

- [x] Add `requirements-ui.txt` with Streamlit.
- [x] Add `ui.py` as an optional web GUI wrapper.
- [x] Keep Streamlit out of core `requirements.txt`.
- [x] Show final answer.
- [x] Show tools used from graph messages.
- [x] Show source filenames.
- [x] Show message timeline.
- [x] Show expandable raw messages.
- [x] Show LangSmith trace status.
- [x] Avoid persistence, auth, streaming, frontend build tooling, and Docker.
- [x] Verify `ui.py` imports with installed UI requirements.
- [x] Verify Streamlit launches with a local health check.

### Phase 10: Manual UI review and screenshots

- [x] Add `docs/manual-ui-review-and-screenshots.md`.
- [x] Add setup and launch steps for the Streamlit UI.
- [x] Add River Otter retrieval proof review steps.
- [x] Add calculator tool review steps.
- [x] Add LangGraph RAG review steps.
- [x] Add raw message inspection steps.
- [x] Add optional LangSmith trace screenshot steps.
- [x] Add screenshot naming and storage guidance.
- [x] Add `assets/screenshots/.gitkeep`.
- [x] Update `.gitignore` for Streamlit secrets, logs, temp files, and raw screenshots.
- [x] Link the guide from README.
- [x] Capture final screenshots for public repo.

## Verification commands

Run these after implementation:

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

# manual screenshot checklist
open docs/manual-ui-review-and-screenshots.md
```

## Build checkpoints

- [x] `400a88c` checkpoint: add supportbot planning docs.
- [x] `2607fcf` checkpoint: scaffold project skeleton.
- [x] `2847cc9` checkpoint: verify MVP architecture.
- [x] `c492ae5` checkpoint: add provider configuration.
- [x] `2bdad1f` checkpoint: add local docs and retriever scaffold.
- [x] `ae7b5c2` checkpoint: add supportbot tools.
- [x] `32768d7` checkpoint: add LangGraph agent.
- [x] `9432268` checkpoint: add CLI runner.
- [x] `dea8b3d` checkpoint: add local eval runner.
- [x] `c647078` checkpoint: draft public repo docs.
- [x] `796e132` checkpoint: record scaffold verification.
- [x] `a495ca1` checkpoint: switch default provider to OpenRouter.
- [x] `6f92602` checkpoint: record OpenRouter provider switch.
- [x] `191af9d` checkpoint: verify OpenRouter runtime.
- [x] `0bf6e3d` checkpoint: record OpenRouter runtime verification.
- [x] `40801ef` checkpoint: strengthen tool-use prompt.
- [x] `2ca1f69` checkpoint: add optional Streamlit inspection UI.
- [x] `7af592d` checkpoint: record Streamlit UI checkpoint.
- [x] `c723ba4` checkpoint: add manual UI review guide.
- [x] `e888f29` checkpoint: record manual UI review guide.

## Done criteria

- [x] `python app.py "What is LangGraph?"` returns a sourced answer.
- [x] `python app.py "According to the local docs, what codename does the SupportBot LangGraph agent use?"` returns `River Otter` with a source filename.
- [x] `python app.py "Calculate 1500 * 0.15 / 1000000"` returns `0.000225`.
- [x] `python eval.py` runs all 8 cases.
- [x] No OpenAI or Anthropic API key is required.
- [x] FAISS index is cached to `data/faiss_index/` after the first run.
- [x] LangSmith tracing works when configured and fails gracefully when disabled.
- [x] Optional Streamlit UI launches with `streamlit run ui.py`.
- [x] Manual UI review and screenshot guide exists.
- [x] Public screenshots are captured under `assets/screenshots/`.
