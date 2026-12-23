from google.adk import Agent
from google.adk.models import LiteLlm
from google.adk.tools import FunctionTool

from poc_03_callbacks_guardrails.callbacks import (
    audit_agent_end,
    audit_agent_start,
    block_banned_keywords,
    guard_protected_service_restart,
    log_model_call,
    redact_sensitive_output,
    slim_tool_logs,
)
from poc_03_callbacks_guardrails.tools import (
    fetch_service_logs,
    restart_service,
)

root_agent = Agent(
    model=LiteLlm(model="ollama_chat/qwen2.5:3b"),
    name="devops_guardrail_agent",
    description="DevOps incident helper with log inspection and service restart tools.",
    instruction=(
        "You are a DevOps incident assistant. "
        "Use `fetch_service_logs` to inspect recent logs for a service, and "
        "`restart_service` when asked to restart a service. "
        "Always report tool results clearly and concisely."
    ),
    tools=[
        fetch_service_logs,
        FunctionTool(restart_service, require_confirmation=True),
    ],
    before_agent_callback=audit_agent_start,
    after_agent_callback=audit_agent_end,
    before_model_callback=[log_model_call, block_banned_keywords],
    after_model_callback=redact_sensitive_output,
    before_tool_callback=guard_protected_service_restart,
    after_tool_callback=slim_tool_logs,
)