from google.adk.tools import ToolContext


def set_user_preference(
    difficulty: str,
    study_style: str,
    tool_context: ToolContext,
) -> dict:
    """Save the user's preferred difficulty and study style across all sessions.

    Args:
        difficulty: Learning level ("beginner", "intermediate", or "advanced").
        study_style: Explanation style ("concise", "examples", or "step-by-step").
    """
    tool_context.state["user:difficulty"] = difficulty.strip().lower()
    tool_context.state["user:study_style"] = study_style.strip().lower()
    return {
        "status": "success",
        "saved_user_preferences": {
            "user:difficulty": tool_context.state["user:difficulty"],
            "user:study_style": tool_context.state["user:study_style"],
        },
    }


def record_quiz_result(
    topic: str,
    score: int,
    total: int,
    tool_context: ToolContext,
) -> dict:
    """Record a quiz result in the current session state only.

    Args:
        topic: Topic name (e.g., "ADK Callbacks", "Python Async").
        score: Number of correct answers.
        total: Total number of questions.
    """
    tool_context.state["current_topic"] = topic
    tool_context.state["last_quiz_score"] = f"{score}/{total}"

    history = list(tool_context.state.get("quiz_history", []))
    history.append({"topic": topic, "score": score, "total": total})
    tool_context.state["quiz_history"] = history

    return {
        "status": "success",
        "topic": topic,
        "last_quiz_score": tool_context.state["last_quiz_score"],
        "attempts_in_session": len(history),
    }