from google.adk.tools import ToolContext

SERVICE_STATUS = {
    "auth-gateway": {"status": "degraded", "sla": "99.9%", "owner": "alice@example.com"},
    "payments-service": {"status": "healthy", "sla": "99.99%", "owner": "bob@example.com"},
    "cache-worker": {"status": "down", "sla": "99.5%", "owner": "carol@example.com"},
}


def check_service_status(service_name: str) -> dict:
    """Look up live status, SLA, and owner for a service.

    Args:
        service_name: Exact service name (e.g., "auth-gateway", "payments-service", "cache-worker").
    """
    info = SERVICE_STATUS.get(service_name.strip().lower())
    if not info:
        return {
            "status": "error",
            "error_message": f"Unknown service '{service_name}'.",
        }
    return {"status": "success", "service": service_name, **info}

def submit_incident_intake(
    service_name: str,
    severity: str,
    symptom: str,
    tool_context: ToolContext,
) -> dict:
    """Save a completed incident intake record to session state.

    Args:
        service_name: Affected service name.
        severity: Incident severity ("low", "medium", or "high").
        symptom: Short description of the observed issue.
    """
    intake = {
        "service_name": service_name.strip().lower(),
        "severity": severity.strip().lower(),
        "symptom": symptom.strip(),
    }
    tool_context.state["incident_intake"] = intake
    return {"status": "success", "intake": intake}