# AGENT.md

## Repository Purpose

`google-adk-pocs` is a hands-on experimentation and learning repository for the **Google Agent Development Kit (ADK)**.  
It contains multiple Proof-of-Concept (POC) agents, where each agent either:
- Demonstrates a distinct ADK capability (e.g., custom tools, built-in tools, multi-agent workflows, callbacks, session state, memory, artifacts, streaming, MCP integration, evaluation), or
- Builds incrementally on an earlier POC to layer in additional ADK functionality.

### Collaboration & Learning Mode
- This repository is for **hands-on learning** of ADK, not fast-forwarding development.
- **Unless the user explicitly asks you to write or modify files**, do **not** create or edit POC code directly. Instead, guide the user with clear step-by-step instructions, sample code snippets, terminal commands (Windows PowerShell), and official ADK documentation references (`https://adk.dev` / `https://google.github.io/adk-docs/`).
- Follow the 12-POC progression in [roadmap.md](./roadmap.md).

---

## Repository Structure & Conventions

Each POC should live in its own top-level directory so that ADK CLI tools (`adk web`, `adk run`, `adk api_server`) can discover and run each agent independently.

Recommended layout for each POC:

```text
<poc_name>/                  # Must start with a letter (ADK requirement), e.g., poc_01_basics_local_agent/ or tool_calling_agent/
├── __init__.py              # Must expose `agent` (e.g., `from . import agent`)
├── agent.py                 # Must define `root_agent`
├── .env.example             # Required environment variables template (never commit `.env`)
├── README.md                # Explains the ADK feature(s) explored, setup, and example prompts
├── tools.py                 # (Optional) Custom tools used by the agent
├── prompts.py               # (Optional) System instructions / prompt templates
├── sub_agents/              # (Optional) Sub-agents for multi-agent POCs
└── tests/                   # (Optional) Unit tests or eval sets for this POC
```

### Isolation vs. Incremental POCs
- **Keep each POC self-contained** by default so changes to one experiment do not break others.
- If a new agent **builds on** a previous POC, copy or clearly reference the baseline in the new POC's `README.md` and note what new ADK functionality was added.
- Avoid introducing tight coupling across POC directories unless a shared utility is explicitly intended.

---

## ADK Development Guidelines

1. **Standard Entry Point**
   - Always define `root_agent` in `agent.py` and import `agent` in `__init__.py` (`from . import agent`).
   - This ensures compatibility with `adk web` (run from the repo root) and `adk run <poc_name>`.

2. **Tool Design**
   - ADK derives tool schemas from Python function signatures, type hints, and docstrings.
   - Always include clear type annotations and descriptive docstrings (parameters, return structure, and behavior) for every custom tool.
   - Return structured dictionaries (e.g., `{"status": "success", ...}` or `{"status": "error", "error_message": ...}`) so agents handle results and errors cleanly.

3. **Secrets & Environment Variables**
   - **Never commit** `.env` files, API keys (such as `GOOGLE_API_KEY`), or service credentials.
   - Provide a `.env.example` in the POC folder (or at the root) documenting required variables (e.g., `GOOGLE_GENAI_USE_VERTEXAI`, `GOOGLE_API_KEY`, `GOOGLE_CLOUD_PROJECT`).
   - Ensure `.env` and local virtual environments (`.venv/`) are ignored by `.gitignore`.

4. **Model Configuration**
   - Keep model selection easy to update (e.g., via an environment variable with a sensible default or a top-level constant in `agent.py`).
   - For local open-weight models via Ollama (default: `qwen3:4b` on GPU), use `LiteLlm(model="ollama_chat/<model_name>")` from `google.adk.models.lite_llm` and set `OLLAMA_API_BASE=http://localhost:11434` in `.env`. Always use the `ollama_chat/` prefix rather than `ollama/`.
   - Keep tool docstrings crisp and concise so they do not bloat the `qwen3:4b` context window.
   - **ADK Version:** This repo uses **ADK 2.x** (`google-adk>=2.17`). Prefer ADK 2.0 `Workflow` graph APIs over deprecated ADK 1 `SequentialAgent` / `ParallelAgent` / `LoopAgent` when building workflows.

5. **Code Quality**
   - Keep `agent.py` readable: separate long instructions into `prompts.py` and complex tools into `tools.py` when a POC grows beyond a minimal example.
   - Preserve existing POCs unless the task specifically asks to extend or fix them.

---

## Workflow When Creating a New POC Agent

When asked to add a new agent or explore a new ADK feature:

1. **Clarify the Scope**: Identify the specific ADK functionality being demonstrated (and whether it stands alone or extends an existing POC).
2. **Create the Directory**: Use a clear, consistent `snake_case` directory name that **starts with a letter** (ADK validates `App.name` from the folder name and rejects names starting with digits, e.g., use `poc_01_...` instead of `01_...`).
3. **Implement the Agent**:
   - Create `__init__.py` and `agent.py` with `root_agent`.
   - Add supporting modules (`tools.py`, `sub_agents/`, callbacks, etc.) as needed.
   - Add `.env.example` if environment variables are required.
4. **Document the POC**:
   - Add a `README.md` inside the POC directory covering:
     - **ADK Feature(s) Demonstrated**
     - **How It Works** (brief architecture/flow)
     - **Setup & Run Commands**
     - **Sample Prompts** to verify the behavior
   - Update the root [README.md](./README.md) if it maintains an index of POCs.
5. **Verify**:
   - Check Python syntax/imports and run any unit tests or `adk` validation available in the environment.
   - Do not claim an agent was run against a live LLM unless it was actually executed and observed.

---

## Environment & Common Commands

Dependencies are managed with **`uv`** (`pyproject.toml` + `uv.lock`) in a shared `.venv/` at the repository root (OS: Windows, PowerShell).

Run from the repository root using `uv run` (or after activating `.\.venv\Scripts\Activate.ps1`):

```powershell
# Add a new dependency or optional extra (e.g., db, eval, a2a)
uv add <package_name>

# Launch the ADK Dev UI (discovers all agent folders in the repo)
uv run adk web

# Run a specific agent in the terminal
uv run adk run <poc_name>

# Start the ADK API server
uv run adk api_server

# Run evaluations (for POCs with eval sets)
uv run adk eval <poc_name> <eval_set_path>
```

---

## POC Index & Roadmap

Full 12-POC learning plan: [roadmap.md](./roadmap.md)

| Directory | ADK Functionality | Model / Setup | Status |
| --- | --- | --- | --- |
| `poc_01_basics_local_agent/` | Basic `Agent` setup (`root_agent`) with local open-weight model | `LiteLlm("ollama_chat/qwen3:4b")` | Working (`adk run` / `adk web`) |
| `poc_02_tools_schema/` | Function tools, `ToolContext` (`temp:` state), `output_schema` + `output_key` | `LiteLlm("ollama_chat/qwen2.5:3b")` | Working (`adk run` / `adk web`) |
| `poc_03_callbacks_guardrails/` | Agent/model/tool callbacks, callback lists, store-and-slim state, `FunctionTool(..., require_confirmation=True)` | `LiteLlm("ollama_chat/qwen2.5:3b")` | Working (`adk run` / `adk web`) |
| `poc_04_persistent_sessions/` | Scoped state (`user:` vs session), `{key?}` instruction templating, SQLite persistence (`DatabaseSessionService`), and Tier-1 `adk eval` | `LiteLlm("ollama_chat/qwen2.5:3b")` | Working (`adk run` / `adk web` / `adk eval`) |
| `poc_05_memory_artifacts/` | Versioned artifacts (`save_artifact`/`load_artifact`/`list_artifacts`), cross-session `InMemoryMemoryService` (`load_memory`/`search_memory`), commented GCP swap-ins, and `IN_ORDER` `adk eval` | `LiteLlm("ollama_chat/qwen3:4b")` | Working (`adk run` / `adk web` / `adk eval`) |
