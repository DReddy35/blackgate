"""The five agent tools and their error types.

Every model gets exactly these tools with exactly these schemas, so differences in
results come from the model, not from the tools it was given. Listing, searching, diffs
and deletes go through ``run_command``.
"""

from typing import Any

from pydantic import BaseModel, ConfigDict

from blackgate.models import ToolCall, ToolErrorKind, ToolName, ToolResult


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


def execute_tool(call: ToolCall) -> ToolResult:
    """Run one tool call in the sandbox and return its result.

    Not implemented yet: this needs the sandbox. Errors will be caught and returned as a
    ``ToolResult`` with ``error`` set, so the model sees them and the run continues.
    """
    raise NotImplementedError
