# Manual UI Review and Screenshot Guide

Use this checklist to review the optional Streamlit UI before publishing the repo. The goal is to prove that SupportBot is not just sending a prompt to an inference API. The screenshots should show the graph behavior: tool calls, retrieved sources, message timeline, and final answer.

## Preconditions

1. Start from a clean working tree or note any uncommitted changes.

   ```bash
   git status --short --branch
   ```

2. Activate the virtualenv and install both core and optional UI dependencies.

   ```bash
   source .venv/bin/activate
   pip install -r requirements.txt
   pip install -r requirements-ui.txt
   ```

3. Confirm `.env` is configured with OpenRouter or Venice.ai.

   Required OpenRouter shape:

   ```env
   LLM_PROVIDER=openrouter
   OPENROUTER_API_KEY=...
   OPENROUTER_BASE_URL=https://openrouter.ai/api/v1
   OPENROUTER_MODEL=mistralai/mistral-small-3.2-24b-instruct
   ```

4. Run the CLI smoke tests first.

   ```bash
   python app.py "According to the local docs, what codename does the SupportBot LangGraph agent use?"
   python app.py "Calculate 1500 * 0.15 / 1000000"
   python eval.py
   ```

   Expected result:

   - `River Otter` query returns a source-backed answer.
   - Calculator query returns `0.000225`.
   - Evals run all 8 cases and meet the pass threshold.

## Launch the UI

```bash
streamlit run ui.py
```

Open the local URL printed by Streamlit, usually:

```text
http://localhost:8501
```

Use a browser window around 1440px wide for screenshots. If possible, use the same browser zoom for every capture.

## Screenshot storage

Save public screenshots in:

```text
assets/screenshots/
```

Recommended names:

```text
01-ui-home.png
02-river-otter-rag.png
03-river-otter-raw-messages.png
04-calculator-tool.png
05-langgraph-rag.png
06-eval-output.png
07-langsmith-trace.png
```

Do not commit screenshots that expose API keys, private LangSmith workspace details, personal browser extensions, unrelated tabs, or local filesystem paths you do not want public.

If you need temporary captures, put them in:

```text
assets/screenshots/raw/
```

That directory is ignored by git.

## Review script

### 1. Home and layout

Query field can be empty for this screenshot.

Capture:

```text
assets/screenshots/01-ui-home.png
```

Check:

- [ ] Page title says `SupportBot`.
- [ ] Caption explains this is a local RAG, tools, and LangGraph inspection UI.
- [ ] Sidebar shows the static graph: `agent -> tools -> agent -> END`.
- [ ] Example query dropdown is visible.
- [ ] Question text area is visible.
- [ ] `Run graph` button is visible.
- [ ] No decorative clutter or generic SaaS styling distracts from inspection.

### 2. River Otter retrieval proof

Run:

```text
According to the local docs, what codename does the SupportBot LangGraph agent use?
```

Capture:

```text
assets/screenshots/02-river-otter-rag.png
```

Check:

- [ ] Final answer includes `River Otter`.
- [ ] Tools used includes `search_docs`.
- [ ] Sources includes `data/docs/langgraph-overview.md`.
- [ ] Execution timeline shows a tool-requesting `AIMessage`.
- [ ] Execution timeline shows a `ToolMessage` after the tool request.
- [ ] The UI makes it clear the answer came from local retrieval.

### 3. Raw message inspection

With the River Otter result still visible, expand `Raw messages`.

Capture:

```text
assets/screenshots/03-river-otter-raw-messages.png
```

Check:

- [ ] Raw messages include the original `HumanMessage`.
- [ ] Raw messages include an `AIMessage` with a `search_docs` tool call.
- [ ] Raw messages include a `ToolMessage` with retrieved local docs.
- [ ] Raw messages include the final `AIMessage`.
- [ ] No secrets or provider API keys are visible.

### 4. Calculator tool proof

Run:

```text
Calculate 1500 * 0.15 / 1000000
```

Capture:

```text
assets/screenshots/04-calculator-tool.png
```

Check:

- [ ] Final answer includes `0.000225`.
- [ ] Tools used includes `calculator`.
- [ ] Sources section says no local sources or is empty.
- [ ] Execution timeline shows calculator tool use.
- [ ] The answer does not invent documentation sources.

### 5. LangGraph overview RAG answer

Run:

```text
What is LangGraph?
```

Capture:

```text
assets/screenshots/05-langgraph-rag.png
```

Check:

- [ ] Final answer explains LangGraph as a stateful graph/workflow system for LLM apps or agents.
- [ ] Tools used includes `search_docs`.
- [ ] Sources includes at least one LangGraph source file.
- [ ] Timeline shows `agent -> tools -> agent` behavior.

### 6. Eval output

Run in the terminal:

```bash
python eval.py
```

Capture terminal output:

```text
assets/screenshots/06-eval-output.png
```

Check:

- [ ] The eval command completes.
- [ ] All 8 cases run.
- [ ] Output clearly shows pass/fail status.
- [ ] Calculator cases pass.
- [ ] Overall pass rate is at least 80%.

### 7. Optional LangSmith trace

Only do this if LangSmith is configured.

Run either the River Otter or LangGraph query, then open the trace in LangSmith.

Capture:

```text
assets/screenshots/07-langsmith-trace.png
```

Check:

- [ ] Trace shows the root graph run.
- [ ] Trace shows the `agent` step.
- [ ] Trace shows `search_docs` or the tools step.
- [ ] Trace shows the final model call.
- [ ] Screenshot does not expose private account details you do not want public.

## UI acceptance checklist

- [ ] The UI helps explain LangGraph better than the CLI alone.
- [ ] The UI shows intermediate messages, not only final answers.
- [ ] Retrieval-backed answers visibly include sources.
- [ ] Calculator answers visibly use the calculator tool.
- [ ] Out-of-scope behavior does not fake local docs.
- [ ] LangSmith disabled state is clear and non-fatal.
- [ ] No secrets appear in the UI or screenshots.
- [ ] Screenshots are saved under `assets/screenshots/` with stable names.

## Troubleshooting

### The UI returns an empty answer

Check that the selected OpenRouter or Venice model supports tool calling. The known-good OpenRouter model used during verification is:

```env
OPENROUTER_MODEL=mistralai/mistral-small-3.2-24b-instruct
```

### The UI does not show sources

Run the River Otter query. If sources are still missing, check whether the model called `search_docs` in the raw messages.

### Streamlit starts on a different port

Use the printed local URL. You can also pin the port:

```bash
streamlit run ui.py --server.port 8501
```

### LangSmith trace is unavailable

The app should still work. Confirm either tracing is disabled intentionally:

```env
LANGCHAIN_TRACING_V2=false
```

or add a valid LangSmith key:

```env
LANGCHAIN_TRACING_V2=true
LANGCHAIN_API_KEY=...
LANGCHAIN_PROJECT=supportbot-mvp
```

## Notes for follow-up

Use this space during review:

```text
Date:
Reviewer:
Provider/model:
LangSmith enabled: yes/no
Eval result:
Screenshots captured:
Issues found:
Follow-up tasks:
```
