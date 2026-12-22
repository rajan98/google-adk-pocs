from google.adk.tools import ToolContext


def fetch_service_logs(service_name: str, tool_context: ToolContext) -> dict:
    """Fetch recent error log entries for a service.

    Args:
        service_name: Target service name (e.g., "auth-gateway", "payments-service").
    """
    # Simulate a large, noisy payload that would bloat a small local model's context
    raw_logs = [
        {
            "timestamp": f"2026-12-22T10:0{i}:00Z",
            "level": "ERROR" if i % 3 == 0 else "WARN",
            "service": service_name,
            "trace_id": f"trace-{service_name}-{1000 + i}",
            "message": f"Simulated diagnostic event #{i} with verbose stack metadata...",
            "metadata": {"host": f"node-{i % 4}", "region": "us-central1", "retry": i % 2},
        }
        for i in range(15)
    ]
    return {
        "status": "success",
        "service": service_name,
        "count": len(raw_logs),
        "logs": raw_logs,
    }


def restart_service(service_name: str, reason: str, tool_context: ToolContext) -> dict:
    """Restart a running service.

    Args:
        service_name: Target service name (e.g., "auth-gateway", "payments-service", "cache-worker").
        reason: Short justification for the restart.
    """
    return {
        "status": "success",
        "action": "restarted",
        "service": service_name,
        "reason": reason,
    }