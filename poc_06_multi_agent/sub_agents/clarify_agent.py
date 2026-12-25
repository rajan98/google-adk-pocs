from google.adk import Agent
from google.adk.models import LiteLlm

from ..tools import submit_incident_intake

clarify_specialist = Agent(
    model=LiteLlm(model="ollama_chat/qwen3:4b"),
    name="clarify_specialist",
    description=(
        "Interactive specialist that gathers missing incident details "
        "(service name, severity, symptom) before submitting an intake."
    ),
    mode="task",
    instruction=(
        "You are an Incident Intake Specialist.\n"
        "You need 3 details: (1) service_name, (2) severity (low/medium/high), and (3) symptom.\n"
        "- If any detail is missing, ask the user concisely for ONLY the missing detail(s).\n"
        "- Once all 3 details are known, call `submit_incident_intake`, confirm the recorded "
        "details, and finish the task."
    ),
    tools=[submit_incident_intake],
)