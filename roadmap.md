# Google ADK Learning Roadmap (POCs 1–12)

> **Cross-Cutting Practice (POC 4+):** Starting from POC 4, each POC includes a lightweight side-by-side `evals/` suite (`adk eval`) so evaluation criteria, tool-trajectory checks, and efficiency metrics are learned gradually rather than deferred until POC 12.

## Phase 1: Single-Agent Foundations (POCs 1–3)

### POC 1 — Minimal Root Agent & Event Loop
- **What to build:** A single-purpose Q&A assistant (`root_agent`) wired to Ollama via `LiteLlm(model="ollama_chat/qwen3:4b")` (or `openai/qwen3:4b` if using Ollama's OpenAI-compatible endpoint) with no tools yet. Run it three ways: `adk run`, `adk web --port 8000`, and a programmatic Python `Runner` loop iterating over events (`event.is_final_response()`).
- **Features to practice:** Project layout (`agent.py`, `__init__.py`, `.env`), `Agent` / `LlmAgent` instructions, event streaming.
- **Done when:** You can send multi-turn messages in `adk web`, inspect the event trace, and reproduce the same single-turn invocation from a standalone Python script.

### POC 2 — Function Tools, `ToolContext`, and Structured Output
- **What to build:** A local DevOps / log-triage helper with 2–3 typed Python functions (e.g., `parse_error_code`, `lookup_service_owner`, `create_ticket_draft`) where Tool A passes intermediate data to Tool B via `temp:` state, and a final variant uses `output_schema` + `output_key` to emit a validated Pydantic object into session state.
- **Features to practice:** Docstring-driven tool schemas (required, optional, Pydantic parameters), `ToolContext`, `temp:` invocation-scoped state, `output_schema` + `output_key`.
- **Done when:** `qwen3:4b` reliably selects the right tool, passes arguments cleanly, and writes schema-valid JSON to `session.state[output_key]`.
  > **Tip:** Keep docstrings crisp and concise so they don't eat your context window.

### POC 3 — Callbacks, Guardrails & Tool Confirmation
- **What to build:** Extend POC 2 with a "delete/restart service" tool and wrap it in guardrails:
  - `before_tool_callback` blocks unauthorized targets and returns an error dict instead of executing.
  - `after_tool_callback` applies the store-and-slim pattern—saving a large raw JSON payload into session state while returning only a short summary to the LLM.
  - `before_model_callback` short-circuits banned keywords (returning a direct `LlmResponse` at zero token cost).
  - `FunctionTool(..., require_confirmation=True)` pauses sensitive writes for user approval.
- **Features to practice:** All 3 callback pairs (agent, model, tool), callback lists (first non-`None` short-circuits), `FunctionTool` boolean confirmation.
  > **Note:** In `after_model_callback`, skip parts containing `part.function_call` so you don't break tool execution.
- **Done when:** Disallowed calls are intercepted before execution, large payloads never bloat the `qwen3:4b` context window, and `require_confirmation` triggers an approval prompt in `adk web`.

---

## Phase 2: State, Persistence, Memory & Ecosystem (POCs 4–7)

### POC 4 — Persistent Sessions & Scoped State
- **What to build:** A study/quiz tutor or ticket tracker backed by `DatabaseSessionService` instead of `InMemorySessionService`. Install `google-adk[db]` (or `uv add "google-adk[db]"`) and start with an async SQLite URL (e.g., via `aiosqlite`) or PostgreSQL (`--session_service_uri="postgresql://..."`).
- **Features to practice:** Creating/resuming sessions (`auto_create_session=True`), modifying state strictly via `callback_context.state[...]` / `tool_context` (so ADK records the delta via `append_event()`), state key scopes (no prefix = session, `user:` = cross-session per user, `temp:` = single invocation), `{key}` templating inside `instruction`, and `await session_service.get_user_state(...)`.
- **Done when:** Stopping and restarting `adk web` preserves both conversation history (events) and `user:` preferences across brand-new sessions.

### POC 5 — Cross-Session Long-Term Memory & Artifacts
- **What to build:** Two connected pieces:
  - **Memory recall:** Capture facts in Session 1 (e.g., coding conventions or past incidents), ingest into `InMemoryMemoryService` via `add_session_to_memory` / `add_events_to_memory` (or explicit `add_memory`), then recall them in Session 2 via a custom tool calling `tool_context.search_memory(query)` or the built-in `load_memory` tool.
  - **Artifacts:** Generate a downloadable Markdown/CSV/PDF report as bytes (`types.Part.from_bytes(...)`), store it with `context.save_artifact(filename, artifact)`, and inspect versions via `list_artifacts` / `load_artifact` using `InMemoryArtifactService` (with `GcsArtifactService` as the cloud swap-in).
- **Features to practice:** `MemoryService` ingestion methods (`add_session_to_memory`, `add_events_to_memory`, `add_memory`), `ArtifactService` versioning. *(In production on Google Cloud, `VertexAiMemoryBankService` replaces `InMemoryMemoryService`.)*
- **Done when:** Session 2 answers a question whose facts only existed in Session 1, and your agent saves and reloads versioned artifact bytes.

### POC 6 — Multi-Agent Delegation & Collaboration Modes
- **What to build:** A coordinator (`root_agent`) delegating to two specialists:
  - A stateless lookup specialist (`mode="single_turn"`)
  - An interactive clarification specialist (`mode="task"`)
  - Plus one helper agent wrapped inside `AgentTool(agent=..., skip_summarization=True)`.
- **Features to practice:** `sub_agents` vs. `AgentTool`, collaboration modes (`chat`, `task`, `single_turn`—set `mode` only on sub-agents, not on the root agent), automatic return-to-parent flow.
  > **Important ADK 2.x nuance:** `Workflow` cannot yet be placed directly inside `LlmAgent.sub_agents` as of 2.6+/2.16, because `Workflow` subclasses `BaseNode` rather than `BaseAgent`.
- **Done when:** Asking a compound question triggers delegation to the right specialist, returns control to the coordinator cleanly, and contrasts handing control off (`sub_agents`) versus calling an agent like a function (`AgentTool`).

### POC 7 — Model Context Protocol (MCP) Tools
- **What to build:** Connect an ADK agent to a local stdio MCP filesystem server (scoped to one sandbox folder) using `McpToolset` and `StdioConnectionParams`, then optionally wrap one of your POC 2 Python functions as an MCP server using `to_mcp_server`.
- **Features to practice:** Synchronous `McpToolset` definition in `agent.py` (required for deployment), strict `tool_filter` allowlist, `tool_name_prefix` (to avoid collisions across servers), `use_mcp_resources=True`, and clean teardown via `await runner.close()`. *(For remote servers later, swap to `StreamableHTTPConnectionParams` with `header_provider`.)*
- **Done when:** Your agent can list and read files strictly inside the allowed directory, cannot see filtered-out tools, and shuts down the stdio subprocess cleanly on exit.

---

## Phase 3: ADK 2.0 Graph Workflows (POCs 8–10)

> Instead of deprecated ADK 1 `SequentialAgent` / `ParallelAgent` / `LoopAgent`, all three POCs below use ADK 2.0's `Workflow` engine.

### POC 8 — Static Graph Basics: Chains, Typed Edges & Conditional Routing
- **What to build:** A ticket/PR triage pipeline:
  `(START, normalize_input, classify_agent, router_node, {"BUG": bug_agent, "DOCS": docs_agent, DEFAULT_ROUTE: clarify_node})`.
- **Features to practice:** Python function nodes (0 tokens!) mixed with `LlmAgent` nodes (defaulting to `single_turn` mode inside graphs—only `START`'s direct successor may run in `chat` mode); separating `Event(output=...)` (passed downstream) from `Event(content=...)` (shown to the user) and `Event(route=...)` (edge selection); Pydantic `input_schema` + `{Class.field}` instruction templates; `DEFAULT_ROUTE` fallback.
- **Done when:** Offline graph construction passes all `Workflow` validation rules (unique node names, reachability from `START`, no incoming edges to `START`, no routes out of `START`, no duplicate edges) and routes inputs across all three branches deterministically.

### POC 9 — Fan-Out / Fan-In, Parallel Workers, Loops & Resilience
- **What to build:** A multi-source incident/refund analyzer that:
  - Fans out concurrently to 3 Python lookups via `(START, (fetch_order, fetch_payment, fetch_history), join_case)` using `JoinNode`.
  - Runs a batch policy check across a dynamic list of line items using `parallel_worker=True`.
  - Routes a draft answer through a critique/policy gate loop with a hard `max_iterations` exit (pure Python router—0 extra LLM calls for loop control).
  - Attaches `RetryConfig` + timeouts to a deliberately flaky node and caps concurrency with `max_concurrency`.
- **Features to practice:** `JoinNode` (multiple terminal nodes producing output without joining raises `WorkflowConfigurationError`), resetting loop iteration counters on finalization so turn 2 starts clean, transient-error-only retry filtering and idempotent retries, nested workflows.
- **Done when:** Lookups run concurrently (total wall-clock ≈ slowest single lookup), the simulated transient failure recovers automatically via retry, and the loop exits cleanly at your policy gate or iteration cap.

### POC 10 — Human-in-the-Loop (HITL) & Dynamic Workflows
- **What to build:** Two complementary versions of the POC 9 approval workflow:
  - **Static handoff:** A `MANUAL_REVIEW` branch yields `RequestInput(message=..., payload=..., response_schema=...)`, pausing execution until a human responds (`rerun_on_resume=False` default routes the reply straight to the next node).
  - **Dynamic workflow:** An imperative `@node(rerun_on_resume=True)` orchestrator calls child nodes dynamically via `ctx.run_node()` (with `use_as_output=True` to avoid duplicate emissions), collects human edits, and resumes cleanly.
- **Features to practice:** Leaf handoff vs. `rerun_on_resume=True` replay behavior (node retry attempt counters reset after a HITL pause), `ctx.run_node()`, and validating that `response_schema` validates rather than reformats human input.
- **Done when:** Triggering a high-risk case pauses the graph, survives until you submit the approval payload, and resumes down the approved or rejected path without re-running completed lookups unnecessarily.

---

## Phase 4: Production Cross-Cutting & Capstone (POCs 11–12)

### POC 11 — App Plugins & Agent-to-Agent (A2A) Services
- **What to build:**
  - Package reusable logging, token/invocation counting, and error tracking inside a `BasePlugin` subclass registered on an `App(..., plugins=[...])` (or test built-in tracing via `adk web --extra_plugins=google.adk.plugins.LoggingPlugin`).
  - Split one specialist out as a standalone remote A2A server on port `8001` (`google-adk[a2a]`, using either `to_a2a(root_agent)` with `uvicorn` or `adk api_server --a2a --port 8001` with `agent.json`) and consume it from your port `8000` root agent via `RemoteA2aAgent`.
- **Features to practice:** Plugin lifecycle hooks (`on_user_message_callback`, `before_run_callback`, `on_run_error_callback`, `close()`), plugin precedence over model-level callbacks, `A2aAgentExecutor` / `A2aRemoteAgentConfig` interceptors.
- **Done when:** Plugin counters capture every agent and tool call across your app without touching agent code, and the port `8000` orchestrator delegates live over HTTP to the port `8001` remote agent.

### POC 12 — Capstone: Full ADK 2.0 Graph + Persistent Sessions + Memory + Evals & Conformance
- **What to build:** Combine POCs 4, 5, 8–10, and 11 into a single end-to-end ADK 2.0 graph assistant (for example, an automated support/refund/ops triage system):
  - Persistent `DatabaseSessionService` (SQLite/PostgreSQL) with `user:` preferences and task state.
  - Cross-session `MemoryService` (save session outcomes + recall past cases on new sessions) + `ArtifactService` for audit reports.
  - Static/dynamic `Workflow` graph with fan-out lookups → `JoinNode` → deterministic policy gate → conditional router → bounded retry/refinement loop → `RequestInput` HITL escalation → final response node.
  - `App` + `BasePlugin` logging/error hooks and `RetryConfig` resilience.
  - **Automated Evaluation Suite (`google-adk[eval]`):**
    - Build `.test.json` / `evalset.json` cases and a `test_config.json`.
    - **Tier 1 (fast, deterministic CI checks — great locally on `qwen3:4b`):** `tool_trajectory_avg_score` (default `1.0`), `response_match_score` (ROUGE-1, default `0.8`), plus the always-on efficiency metrics (`tool_call_count_v1`, `inference_call_count_v1`, `token_usage_v1`, `invocation_duration_v1`).
    - **Tier 2 (LLM-as-a-judge checks):** `final_response_match_v2`, `rubric_based_final_response_quality_v1`, `rubric_based_tool_use_quality_v1`, `rubric_based_multi_turn_trajectory_quality_v1`, `hallucinations_v1`, `safety_v1`, `multi_turn_task_success_v1`, and `multi_turn_trajectory_quality_v1`.
    - Run via `adk eval` CLI and integrate into `pytest` via `AgentEvaluator`.
  - **Conformance regression baselines:** Create a `tests/<category>/<case>/` folder with `spec.yaml`, record golden `generated-recordings.yaml` and `generated-session.yaml`, and verify against live runs with `adk conformance`.
- **Done when:** Your offline unit tests validate the graph topology (`Workflow(...)`), `adk eval` passes your deterministic + rubric thresholds, efficiency metrics show no unexpected token/call regressions, and modifying a prompt or node breaks/flags the `adk conformance` baseline cleanly.

---

## Suggested Workspace Layout & Official Reference Docs

Keep each POC as a sibling folder under one `google-adk-pocs/` workspace so you can switch agents straight from the `adk web` dropdown without creating 12 separate virtual environments:

```text
google-adk-pocs/
├── pyproject.toml              # uv project: google-adk[db,eval,a2a]>=2.7, litellm>=1.84
├── poc_01_basics_local_agent/
├── poc_02_tools_schema/
├── ...
├── poc_12_capstone/
│   ├── agent.py                # App(name=..., root_node=workflow, plugins=[...])
│   ├── evals/                  # evalset.json + test_config.json
│   └── tests/                  # adk conformance spec.yaml + golden recordings
└── shared/                     # Reusable Ollama LiteLlm config + helper utilities
```

### Official Reference Resources
- **Official docs hub:** https://adk.dev (plus `llms.txt` and `llms-full.txt` in https://github.com/google/adk-docs if you want to feed ADK 2.0 docs directly into your IDE coding assistant).
- **Graph runtime deep dives:**
  - https://github.com/google/adk-python/blob/main/docs/guides/workflow/graph/index.md
  - https://adk.dev/graphs/routes/
  - https://adk.dev/graphs/data-handling/
  - https://adk.dev/graphs/retry/
  - https://adk.dev/graphs/human-input/
- **State, memory, artifacts & evals:**
  - https://adk.dev/sessions/session/
  - https://adk.dev/sessions/state/
  - https://adk.dev/sessions/memory/
  - https://adk.dev/artifacts/
  - https://adk.dev/evaluate/
  - https://adk.dev/evaluate/criteria/
- **MCP, plugins & A2A:**
  - https://adk.dev/tools-custom/mcp-tools/
  - https://adk.dev/plugins/
  - https://adk.dev/a2a/quickstart-exposing/
  - https://adk.dev/a2a/quickstart-consuming/
- **Reference walkthroughs:** Google Cloud's *"Graph Workflows in ADK: Everything You Need to Know"* (Sept 2026) and *"Migrating from ADK 1 to ADK 2 graph workflows"* (Dec 2026) are especially useful right before POC 8.
