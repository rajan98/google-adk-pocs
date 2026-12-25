from google.adk import Agent
from google.adk.models import LiteLlm

from .sub_agents.lookup_agent import lookup_specialist

root_agent = Agent(
    model=LiteLlm(model="ollama_chat/qwen3:4b"),
    name="ops_coordinator",
    description="Coordinator agent that delegates requests to specialized ops agents.",
    instruction=(
        "You are an Operations Coordinator.\n"
        "- For service status, SLA, or owner lookups, delegate to `lookup_specialist`.\n"
        "- For general greetings or unrelated questions, answer directly and briefly."
    ),
    sub_agents=[lookup_specialist],
)