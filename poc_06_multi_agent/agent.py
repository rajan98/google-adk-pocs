from google.adk import Agent
from google.adk.models import LiteLlm
from google.adk.tools import AgentTool

from .sub_agents.clarify_agent import clarify_specialist
from .sub_agents.formatter_agent import slack_formatter_agent
from .sub_agents.lookup_agent import lookup_specialist

root_agent = Agent(
    model=LiteLlm(model="ollama_chat/qwen3:4b"),
    name="ops_coordinator",
    description="Coordinator agent that delegates requests to specialized ops agents.",
    instruction=(
        "You are an Operations Coordinator.\n"
        "- For service status, SLA, or owner lookups, delegate to `lookup_specialist`.\n"
        "- When a user wants to file/report an incident with missing details, "
        "delegate to `clarify_specialist`.\n"
        "- When asked to format a Slack alert, call the `slack_formatter_agent` tool.\n"
        "- For general greetings or unrelated questions, answer directly and briefly."
    ),
    sub_agents=[lookup_specialist, clarify_specialist],
    tools=[AgentTool(agent=slack_formatter_agent, skip_summarization=True)],
)