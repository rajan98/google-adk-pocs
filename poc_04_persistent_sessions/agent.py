from google.adk import Agent
from google.adk.models import LiteLlm

from poc_04_persistent_sessions.tools import (
    record_quiz_result,
    set_user_preference,
)

root_agent = Agent(
    model=LiteLlm(model="ollama_chat/qwen2.5:3b"),
    name="study_tutor_agent",
    description="Persistent study tutor that remembers user preferences and session quiz scores.",
    instruction=(
        "You are a helpful study tutor.\n"
        "Current user profile from state:\n"
        "- Difficulty: {user:difficulty?}\n"
        "- Study style: {user:study_style?}\n"
        "Current session state:\n"
        "- Topic: {current_topic?}\n"
        "- Last quiz score: {last_quiz_score?}\n\n"
        "Rules:\n"
        "1. Always adapt your explanations to the user's Difficulty and Study style above "
        "(default to intermediate and concise if blank).\n"
        "2. Use `set_user_preference` when the user asks to change difficulty or study style.\n"
        "3. Use `record_quiz_result` when logging a quiz score."
    ),
    tools=[set_user_preference, record_quiz_result],
)