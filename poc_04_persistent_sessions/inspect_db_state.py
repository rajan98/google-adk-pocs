import asyncio
from pathlib import Path

from google.adk.sessions import DatabaseSessionService


async def main() -> None:
    db_path = Path(__file__).parent / ".adk" / "session.db"
    db_url = f"sqlite+aiosqlite:///{db_path.as_posix()}"

    session_service = DatabaseSessionService(db_url=db_url)

    # Read cross-session user: state directly from SQLite
    user_state = await session_service.get_user_state(
        app_name="poc_04_persistent_sessions",
        user_id="user",
    )
    print("Persisted user: state ->", user_state)

    # List all persisted sessions for this user
    sessions_resp = await session_service.list_sessions(
        app_name="poc_04_persistent_sessions",
        user_id="user",
    )
    print(f"Found {len(sessions_resp.sessions)} session(s):")
    for s in sessions_resp.sessions:
        print(f"  - {s.id}: state={s.state}")


if __name__ == "__main__":
    asyncio.run(main())