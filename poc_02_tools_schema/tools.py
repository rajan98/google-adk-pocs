from google.adk.tools import tool_context, ToolContext

SERVICE_OWNERS = {
    "auth-gateway": {"team": "Identity & Access", "owner": "alice@example.com", "oncall": "@alice-oncall"},
    "payments-service": {"team": "Core Payments", "owner": "bob@example.com", "oncall": "@bob-oncall"},
}

def parse_error_code(error_code: str, tool_context: ToolContext) -> dict:
    """
    Parse an error code to get the failed service and severity.

    Args:
        error_code: Error code text to look up (e.g., "ERR_AUTH_401", "ERR_PAY_500").
    """
    error_code_lower = error_code.lower()

    if "err_auth_401" in error_code_lower:
        service, severity, code = "auth-gateway", "medium", "ERR_AUTH_401"
    elif "err_pay_500" in error_code_lower:
        service, severity, code = "payments-service", "high", "ERR_PAY_500"
    elif "err_db_530" in error_code_lower:
        service, severity, code = "db-service", "high", "ERR_DB_530"
    else:
        return {"status": "error", "error_message": "Unable to find the error code specified."}

    parsed = {"error_code": code, "failed_service": service, "severity": severity}
    tool_context.state["temp:parsed_error"] = parsed
    return {"status": "success", **parsed}

def lookup_service_owner(service_name: str, include_oncall: bool = True) -> dict:
    """Look up the owning team and contact for a given service name.

    Args:
        service_name: Exact service name (e.g., "auth-gateway", "payments-service").
        include_oncall: Whether to include the current on-call handle. Defaults to True.
    """
    info = SERVICE_OWNERS.get(service_name.lower())
    if not info:
        return {"status": "error", "error_message": f"No owner found for '{service_name}'."}

    result = {"status": "success", "service": service_name, "team": info["team"], "owner": info["owner"]}
    if include_oncall:
        result["oncall"] = info["oncall"]
    return result

def create_ticket_draft(summary: str, tool_context: ToolContext) -> dict:
    """Create a triage ticket draft using the error parsed earlier in this turn.

    Args:
        summary: Short one-line summary of the issue for the ticket title.
    """
    parsed = tool_context.state.get("temp:parsed_error")
    if not parsed:
        return {
            "status": "error",
            "error_message": "No parsed error in state. Call parse_error_code first.",
        }

    return {
        "status": "success",
        "ticket": {
            "title": f"[{parsed['severity'].upper()}] {parsed['error_code']}: {summary}",
            "service": parsed["failed_service"],
            "severity": parsed["severity"],
            "error_code": parsed["error_code"],
        },
    }