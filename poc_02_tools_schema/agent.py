from pydantic import BaseModel, Field
from google.adk import Agent
from google.adk.models import LiteLlm
from poc_02_tools_schema.tools import (
    parse_error_code,
    lookup_service_owner,
    create_ticket_draft,
)

class TriageReport(BaseModel):
    status: str = Field(description="'success' if triaged, or 'not_found' if error code is unknown.")
    error_code: str = Field(description="The normalized error code, or 'unknown'.")
    failed_service: str = Field(description="The failed service name, or 'unknown'.")
    severity: str = Field(description="Severity level (low, medium, high), or 'unknown'.")
    owner: str = Field(description="Owner email/contact, or 'unknown'.")
    ticket_title: str = Field(description="Drafted ticket title, or 'N/A'.")

root_agent = Agent(
    # Always use the "ollama_chat/" prefix (not "ollama/") to avoid
    # dropped context or tool-calling loops.
    model=LiteLlm(
        # model="ollama_chat/qwen3:4b",
        model="ollama_chat/qwen2.5:3b",

    ),
    name="basic_local_agent",
    description="DevOps log-triage assistant for error codes and service ownership.",
    instruction=( "You are a DevOps triage assistant. "
        "When given an error code: 1) call parse_error_code, "
        "2) if found, call lookup_service_owner and create_ticket_draft. "
        "IMPORTANT: Always return your final answer using the TriageReport schema "
        "(via set_model_response). Never reply with plain text—even if an error code "
        "is not found, set status='not_found' and fill missing fields with 'unknown'."
    ),
    tools=[parse_error_code, lookup_service_owner, create_ticket_draft],
    output_schema=TriageReport,
    output_key="triage_report",
)