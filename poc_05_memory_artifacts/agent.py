from google.adk import Agent
from google.adk.models import LiteLlm

from .tools import (
    list_saved_reports,
    read_saved_report,
    save_incident_report,
)

root_agent = Agent(
    model=LiteLlm(model="ollama_chat/qwen2.5:3b"),
    name="postmortem_assistant",
    description="Incident postmortem assistant that saves versioned Markdown reports and recalls past incidents.",
    instruction=(
        "You are an Incident Postmortem Assistant.\n"
        "- Use `save_incident_report` when asked to create or update a postmortem report.\n"
        "- Use `list_saved_reports` to check which report files exist.\n"
        "- Use `read_saved_report` to read a specific report (or version).\n"
        "Report the saved filename and version number clearly."
    ),
    tools=[save_incident_report, list_saved_reports, read_saved_report],
)