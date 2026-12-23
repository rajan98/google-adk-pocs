from google.adk.tools import ToolContext
from google.genai import types


async def save_incident_report(
    filename: str,
    title: str,
    summary: str,
    root_cause: str,
    tool_context: ToolContext,
) -> dict:
    """Generate and save a Markdown incident postmortem report as a versioned artifact.

    Args:
        filename: File name ending in .md (e.g., "postmortem_auth.md").
        title: Short title of the incident.
        summary: Brief summary of what happened.
        root_cause: Identified root cause.
    """
    markdown = (
        f"# {title}\n\n"
        f"## Summary\n{summary}\n\n"
        f"## Root Cause\n{root_cause}\n"
    )
    artifact_part = types.Part.from_bytes(
        data=markdown.encode("utf-8"),
        mime_type="text/markdown",
    )
    version = await tool_context.save_artifact(
        filename=filename,
        artifact=artifact_part,
    )
    return {
        "status": "success",
        "filename": filename,
        "version": version,
        "bytes_saved": len(markdown.encode("utf-8")),
    }


async def list_saved_reports(tool_context: ToolContext) -> dict:
    """List all artifact filenames saved in the current session."""
    files = await tool_context.list_artifacts()
    return {"status": "success", "artifacts": files}


async def read_saved_report(
    filename: str,
    tool_context: ToolContext,
    version: int | None = None,
) -> dict:
    """Load a saved Markdown report artifact (optionally by version number).

    Args:
        filename: Name of the saved artifact (e.g., "postmortem_auth.md").
        version: Optional 0-based version number; omits for latest version.
    """
    part = await tool_context.load_artifact(filename=filename, version=version)
    if part is None or not part.inline_data or not part.inline_data.data:
        return {
            "status": "error",
            "error_message": f"Artifact '{filename}' (version={version}) not found.",
        }

    content = part.inline_data.data.decode("utf-8")
    return {
        "status": "success",
        "filename": filename,
        "version": version if version is not None else "latest",
        "content": content,
    }

async def recall_past_incidents(query: str, tool_context: ToolContext) -> dict:
    """Search cross-session long-term memory for past incidents or fixes.

    Args:
        query: Keywords describing the incident, service, or root cause.
    """
    response = await tool_context.search_memory(query=query)
    matches = []
    for entry in response.memories:
        text = ""
        if entry.content and entry.content.parts:
            text = " ".join(p.text for p in entry.content.parts if p.text)
        matches.append(
            {
                "author": entry.author,
                "timestamp": entry.timestamp,
                "text": text,
            }
        )

    return {
        "status": "success",
        "query": query,
        "match_count": len(matches),
        "matches": matches,
    }