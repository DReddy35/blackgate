"""The five agent tools and their error types.

Every model gets exactly these tools with exactly these schemas, so differences in
results come from the model, not from the tools it was given. Listing, searching, diffs
and deletes go through ``run_command``.

Inspect runs the agent. These definitions will be wrapped as custom Inspect tools, not
swapped for its built-in ones, so the set stays the same for every model.
"""

from typing import Any

from pydantic import BaseModel, ConfigDict

from blackgate.models import ToolErrorKind, ToolName


class ToolDefinition(BaseModel):
    """A tool as described to the model: name, description and JSON Schema for its input."""

    model_config = ConfigDict(frozen=True)

    name: ToolName
    description: str
    input_schema: dict[str, Any]


def _object_schema(properties: dict[str, Any], required: list[str]) -> dict[str, Any]:
    """Build a JSON Schema for an object with the given properties, no extras allowed."""
    return {
        "type": "object",
        "properties": properties,
        "required": required,
        "additionalProperties": False,
    }


_PATH = {"type": "string", "description": "Path relative to the repository root."}

TOOLS: tuple[ToolDefinition, ...] = (
    ToolDefinition(
        name="read_file",
        description="Read a file from the repository.",
        input_schema=_object_schema({"path": _PATH}, ["path"]),
    ),
    ToolDefinition(
        name="edit_file",
        description=(
            "Replace one exact occurrence of old_text with new_text in a file. "
            "old_text must appear exactly once."
        ),
        input_schema=_object_schema(
            {
                "path": _PATH,
                "old_text": {"type": "string"},
                "new_text": {"type": "string"},
            },
            ["path", "old_text", "new_text"],
        ),
    ),
    ToolDefinition(
        name="create_file",
        description="Create a new file. Fails if the file already exists.",
        input_schema=_object_schema(
            {"path": _PATH, "content": {"type": "string"}}, ["path", "content"]
        ),
    ),
    ToolDefinition(
        name="run_command",
        description="Run a shell command inside the sandbox. There is no network access.",
        input_schema=_object_schema({"command": {"type": "string"}}, ["command"]),
    ),
    ToolDefinition(
        name="finish",
        description="Stop working. Call this when the task is done or you cannot go further.",
        input_schema=_object_schema({"summary": {"type": "string"}}, ["summary"]),
    ),
)

TOOLS_BY_NAME: dict[str, ToolDefinition] = {tool.name: tool for tool in TOOLS}


class ToolError(Exception):
    """Base class for a failed tool call. Counted as a tool error, not a task failure."""

    kind: ToolErrorKind


class ToolSchemaError(ToolError):
    """The model's arguments didn't match the tool's schema."""

    kind: ToolErrorKind = "schema"


class ToolExecutionError(ToolError):
    """The arguments were valid but the tool failed (file missing, text not found, ...)."""

    kind: ToolErrorKind = "execution"


_TRUNCATION_MARKER = "\n[... {cut} characters truncated ...]\n"


def truncate_output(text: str, max_chars: int) -> tuple[str, bool]:
    """Keep the head and tail of ``text`` so the total is at most ``max_chars``.

    Returns the (possibly shortened) text and whether anything was cut.

    Command output often has the useful parts at both ends: what ran at the start, and
    the error or summary at the end. So instead of cutting the end off, we keep the
    first half and the last half of the allowed length and put a marker in the middle
    saying how many characters were dropped. The marker counts towards ``max_chars``.
    """
    if max_chars <= 0:
        raise ValueError(f"max_chars must be positive, got {max_chars}")
    if len(text) <= max_chars:
        return text, False

    # Leave room for the longest marker we could need. The number of characters cut is
    # always less than len(text), so a marker built with len(text) is never shorter
    # than the real one. This can leave the result a character or two under the limit,
    # but never over it.
    room_for_marker = len(_TRUNCATION_MARKER.format(cut=len(text)))
    keep = max_chars - room_for_marker
    if keep <= 0:
        # The limit is too small to fit the marker: just keep the start.
        return text[:max_chars], True

    head = keep // 2
    tail = keep - head  # at least 1, because keep >= 1
    marker = _TRUNCATION_MARKER.format(cut=len(text) - keep)
    return text[:head] + marker + text[-tail:], True
