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