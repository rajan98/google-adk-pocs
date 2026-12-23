import time
from typing import Any

from google.adk.agents.callback_context import CallbackContext
from google.adk.models.llm_request import LlmRequest
from google.adk.models.llm_response import LlmResponse
from google.adk.tools import ToolContext
from google.adk.tools.base_tool import BaseTool
from google.genai import types

PROTECTED_SERVICES = {"payments-service", "prod-db", "auth-gateway"}
BANNED_KEYWORDS = ("drop database", "bypass audit", "rm -rf")

def guard_protected_service_restart(
    tool: BaseTool,
    args: dict[str, Any],
    tool_context: ToolContext,
) -> dict[str, Any] | None:
    """Block `restart_service` on protected services before execution."""
    if tool.name != "restart_service":
        return None  # Let other tools (like fetch_service_logs) run normally

    target = str(args.get("service_name", "")).strip().lower()
    if target in PROTECTED_SERVICES:
        print(f"[before_tool_callback] BLOCKED restart_service for '{target}'")
        return {
            "status": "blocked",
            "error_message": (
                f"Policy violation: '{target}' is a protected service and cannot "
                "be restarted via this agent."
            ),
        }

    print(f"[before_tool_callback] ALLOWED restart_service for '{target}'")
    return None

def slim_tool_logs(
    tool: BaseTool,
    args: dict[str, Any],
    tool_context: ToolContext,
    tool_response: dict[str, Any],
) -> dict[str, Any] | None:
    """Store full log payloads in session state and return a slim summary to the LLM."""
    if tool.name != "fetch_service_logs":
        return None  # Leave other tool responses untouched

    if tool_response.get("status") != "success":
        return None

    raw_logs = tool_response.get("logs", [])
    service = tool_response.get("service", "unknown")

    # 1. Store the full payload in state (never sent to the LLM)
    tool_context.state["last_raw_logs"] = {
        "service": service,
        "count": len(raw_logs),
        "logs": raw_logs,
    }

    # 2. Compute a compact summary for the LLM
    error_count = sum(1 for log in raw_logs if log.get("level") == "ERROR")
    warn_count = sum(1 for log in raw_logs if log.get("level") == "WARN")
    sample_traces = [log.get("trace_id") for log in raw_logs[:3]]

    print(
        f"[after_tool_callback] Stored {len(raw_logs)} raw logs in state; "
        f"returning slim summary ({error_count} errors, {warn_count} warnings) to LLM."
    )

    return {
        "status": "success",
        "service": service,
        "total_logs": len(raw_logs),
        "error_count": error_count,
        "warn_count": warn_count,
        "sample_trace_ids": sample_traces,
        "note": "Full raw logs saved to session state['last_raw_logs'].",
    }

# --- Agent Callbacks ---

def audit_agent_start(callback_context: CallbackContext) -> types.Content | None:
    """Record turn start time and increment turn counter in session state."""
    callback_context.state["temp:turn_start_ts"] = time.perf_counter()
    turns = int(callback_context.state.get("turn_count", 0)) + 1
    callback_context.state["turn_count"] = turns
    print(f"[before_agent_callback] Turn #{turns} started")
    return None


def audit_agent_end(callback_context: CallbackContext) -> types.Content | None:
    """Compute turn duration and store it in session state."""
    start = callback_context.state.get("temp:turn_start_ts")
    if start is not None:
        elapsed_ms = round((time.perf_counter() - start) * 1000, 1)
        callback_context.state["last_turn_duration_ms"] = elapsed_ms
        print(f"[after_agent_callback] Turn finished in {elapsed_ms} ms")
    return None


# --- Model Callbacks (used as a list to demonstrate short-circuiting) ---

def log_model_call(
    callback_context: CallbackContext,
    llm_request: LlmRequest,
) -> LlmResponse | None:
    """First callback in list: logs the request and returns None to continue."""
    msg_count = len(llm_request.contents or [])
    print(f"[before_model_callback #1] Sending {msg_count} message(s) to LLM")
    return None


def block_banned_keywords(
    callback_context: CallbackContext,
    llm_request: LlmRequest,
) -> LlmResponse | None:
    """Second callback in list: short-circuits banned prompts at 0 token cost."""
    contents = llm_request.contents or []
    last_text = ""
    for content in reversed(contents):
        if content.role == "user" and content.parts:
            last_text = " ".join(p.text for p in content.parts if p.text).lower()
            break

    for kw in BANNED_KEYWORDS:
        if kw in last_text:
            print(f"[before_model_callback #2] BLOCKED keyword '{kw}' (0 LLM tokens used)")
            return LlmResponse(
                content=types.Content(
                    role="model",
                    parts=[
                        types.Part.from_text(
                            text=f"Request blocked by policy: '{kw}' is not permitted."
                        )
                    ],
                )
            )
    return None


def redact_sensitive_output(
    callback_context: CallbackContext,
    llm_response: LlmResponse,
) -> LlmResponse | None:
    """Redact accidental secret patterns in text parts while preserving function_call parts."""
    if not llm_response.content or not llm_response.content.parts:
        return None

    modified = False
    new_parts: list[types.Part] = []

    for part in llm_response.content.parts:
        # CRITICAL: Never alter or drop function_call parts!
        if part.function_call:
            new_parts.append(part)
            continue

        if part.text and "sk-secret-" in part.text:
            redacted = part.text.replace("sk-secret-", "[REDACTED]-")
            new_parts.append(types.Part.from_text(text=redacted))
            modified = True
        else:
            new_parts.append(part)

    if modified:
        print("[after_model_callback] Redacted sensitive token in model output")
        return LlmResponse(
            content=types.Content(role=llm_response.content.role, parts=new_parts)
        )

    return None