from google.adk.agents.llm_agent import Agent
from google.adk.models.lite_llm import LiteLlm

root_agent = Agent(
    # Always use the "ollama_chat/" prefix (not "ollama/") to avoid
    # dropped context or tool-calling loops.
    model=LiteLlm(model="ollama_chat/qwen3:4b"),
    name="basic_local_agent",
    description="A basic helpful assistant running on a local qwen3:4b model.",
    instruction="You are a concise, helpful AI assistant. Answer questions clearly.",
)