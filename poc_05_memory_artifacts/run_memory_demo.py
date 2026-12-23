import asyncio
from pathlib import Path

from dotenv import load_dotenv
from google.adk.artifacts import InMemoryArtifactService
from google.adk.memory import InMemoryMemoryService
from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService
from google.genai import types

# Load poc_05_memory_artifacts/.env (OLLAMA_API_BASE=http://localhost:11434)
load_dotenv(Path(__file__).parent / ".env")

from poc_05_memory_artifacts.agent import root_agent  # noqa: E402

APP_NAME = "poc_05_memory_artifacts"
USER_ID = "devops_engineer"


async def ask(runner: Runner, session_id: str, prompt: str) -> str:
    """Send one user message and return the final text response."""
    content = types.Content(role="user", parts=[types.Part.from_text(text=prompt)])
    final_text = ""
    async for event in runner.run_async(
        user_id=USER_ID,
        session_id=session_id,
        new_message=content,
    ):
        if event.is_final_response() and event.content and event.content.parts:
            final_text = "".join(p.text for p in event.content.parts if p.text)
    return final_text


async def main() -> None:
    session_service = InMemorySessionService()

    # Local MemoryService (default for local dev/testing)
    memory_service = InMemoryMemoryService()

    # Local ArtifactService (default for local dev/testing)
    artifact_service = InMemoryArtifactService()

    # --- GCP Production Swap-In (uncomment when deploying to Google Cloud) ---
    # from google.adk.memory import VertexAiMemoryBankService
    # from google.adk.artifacts import GcsArtifactService
    #
    # memory_service = VertexAiMemoryBankService(
    #     project="YOUR_GCP_PROJECT_ID",
    #     location="us-central1",
    #     agent_engine_id="YOUR_AGENT_ENGINE_ID",
    # )
    # artifact_service = GcsArtifactService(bucket_name="YOUR_GCS_ARTIFACT_BUCKET")
    # -----------------------------------------------------------------------

    runner = Runner(
        app_name=APP_NAME,
        agent=root_agent,
        session_service=session_service,
        memory_service=memory_service,
        artifact_service=artifact_service,
        auto_create_session=True,
    )

    # --- Session 1: Handle an incident & save an artifact ---
    print("=== Session 1: Recording incident ===")
    s1_reply = await ask(
        runner,
        session_id="session-inc-01",
        prompt=(
            "Save a report named postmortem_redis.md titled 'Redis Exhaustion' "
            "with summary 'Login 504s at 09:00 UTC' and "
            "root cause 'Max connections capped at 50 in redis.conf'."
        ),
    )
    print("Session 1 reply:", s1_reply)

    # Ingest Session 1 events into long-term MemoryService
    session1 = await session_service.get_session(
        app_name=APP_NAME,
        user_id=USER_ID,
        session_id="session-inc-01",
    )
    await memory_service.add_session_to_memory(session1)
    print("\n[Memory] Ingested Session 1 into InMemoryMemoryService.\n")

    # --- Session 2: Brand-new session recalls Session 1 facts ---
    print("=== Session 2: Recalling past incident ===")
    s2_reply = await ask(
        runner,
        session_id="session-inc-02",
        prompt="Search past incidents for Redis and tell me what caused the login 504s.",
    )
    print("Session 2 reply:", s2_reply)

    await runner.close()


if __name__ == "__main__":
    asyncio.run(main())