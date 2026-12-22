from typing import Any

from google.adk.tools import ToolContext
from google.adk.tools.base_tool import BaseTool

PROTECTED_SERVICES = {"payments-service", "prod-db", "auth-gateway"}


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