from google.adk import Agent
from google.adk.models import LiteLlm

slack_formatter_agent = Agent(
    model=LiteLlm(model="ollama_chat/qwen3:4b"),
    name="slack_formatter_agent",
    description="Formats raw incident details into a clean, ready-to-post Slack alert message.",
    instruction=(
        "Format the given incident details into a concise Slack alert using exactly this template:\n"
        "*[ALERT - <SEVERITY>]* `<service>`\n"
        "> *Issue:* <summary>\n"
        "> *Action:* Investigating now. Thread updates to follow."
    ),
)