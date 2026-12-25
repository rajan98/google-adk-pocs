from google.adk import Agent
from google.adk.models import LiteLlm

from ..tools import check_service_status

lookup_specialist = Agent(
    model=LiteLlm(model="ollama_chat/qwen3:4b"),
    name="lookup_specialist",
    description="Stateless specialist that checks service status, SLA, and owner.",
    mode="single_turn",
    instruction=(
        "You are a concise service-status lookup specialist. "
        "Call `check_service_status` for the requested service and report "
        "its status, SLA, and owner."
    ),
    tools=[check_service_status],
)