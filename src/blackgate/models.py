"""Typed data models shared by every part of the harness.

These are Pydantic models: classes that check their fields when you create them, so a
bad task.yaml or a malformed trace line fails loudly at load time instead of halfway
through a run. ``extra="forbid"`` makes a misspelt field an error rather than something
silently ignored.
"""

from datetime import datetime
from typing import Annotated, Any, Literal

from pydantic import BaseModel, ConfigDict, Field, StringConstraints

# Defaults from the v0.1 design. Change them here, not at call sites.
DEFAULT_MAX_STEPS = 30
DEFAULT_TIMEOUT_SECONDS = 600
DEFAULT_MEMORY_LIMIT = "4g"
DEFAULT_MAX_OUTPUT_CHARS = 8000

GitSha = Annotated[str, StringConstraints(pattern=r"^[0-9a-f]{40}$")]
"""A full Git SHA. A short one can't be compared for equality with ``git rev-parse HEAD``."""

ImageId = Annotated[str, StringConstraints(pattern=r"^sha256:[0-9a-f]{64}$")]
"""A Docker image ID. Unlike a tag, it can't be moved to a different image."""

ToolName = Literal["read_file", "edit_file", "create_file", "run_command", "finish"]
"""The five tools every model gets. No model gets more or fewer."""

ProviderName = Literal["anthropic", "openai", "ollama"]

ToolErrorKind = Literal["schema", "execution"]
"""Why a tool call failed.

``schema``: the model sent arguments that don't match the tool's schema.
``execution``: the arguments were fine but the tool failed (e.g. file not found).
Both are counted separately from the task itself failing.
"""


class StrictModel(BaseModel):
    """Base class: reject unknown fields."""

    model_config = ConfigDict(extra="forbid")


class TaskSpec(StrictModel):
    """One task, as described by its ``task.yaml``."""

    id: str
    source: Literal["own", "swe-bench-verified"]
    language: str
    difficulty: Literal["easy", "medium", "hard"]
    type: str = Field(description="Kind of task, e.g. 'bug'.")
    image: str = Field(description="Pre-built Docker image with dependencies baked in.")
    image_id: ImageId | None = Field(
        default=None,
        description="ID of the frozen image, as `docker image inspect` reports it. None until "
        "the image has been built and checked.",
    )
    platform: str | None = Field(
        default=None, description="Platform the image was built for, e.g. 'linux/arm64'."
    )
    source_commit: GitSha | None = Field(
        default=None,
        description="Commit in the original repo the task was exported from. For the record "
        "only: when the image has its own history, this commit doesn't exist inside it.",
    )
    base_commit: GitSha = Field(
        description="The commit checked out in the image. Diffs are taken from it and patches "
        "are applied to it."
    )
    base_tree: GitSha | None = Field(
        default=None, description="Git tree of `base_commit`: the identity of the files alone."
    )
    test_cmd: str
    test_paths: list[str] = Field(
        description="Test files and folders. The agent's changes to these are discarded "
        "before grading."
    )
    timeout_seconds: int = Field(default=DEFAULT_TIMEOUT_SECONDS, gt=0)


class RunConfig(StrictModel):
    """Settings for one run of one model on one task."""

    model: str
    provider: ProviderName
    max_steps: int = Field(default=DEFAULT_MAX_STEPS, gt=0)
    timeout_seconds: int = Field(default=DEFAULT_TIMEOUT_SECONDS, gt=0)
    memory_limit: str = DEFAULT_MEMORY_LIMIT
    max_output_chars: int = Field(default=DEFAULT_MAX_OUTPUT_CHARS, gt=0)
    temperature: float | None = Field(
        default=None,
        description="None means use the provider's default. The value actually used is "
        "recorded in the trace.",
    )


class ToolCall(StrictModel):
    """A tool call the model asked for."""

    id: str
    name: ToolName
    arguments: dict[str, Any]


class ToolResult(StrictModel):
    """What the harness sent back to the model for one tool call."""

    call_id: str
    output: str
    error: ToolErrorKind | None = None
    truncated: bool = False


class RunMetrics(StrictModel):
    """Summary numbers for one finished run."""

    passed: bool
    tests_passed_ratio: float = Field(ge=0.0, le=1.0)
    steps: int = Field(ge=0)
    tool_calls: int = Field(ge=0)
    tool_errors: int = Field(ge=0)
    tokens_in: int = Field(ge=0)
    tokens_out: int = Field(ge=0)
    duration_seconds: float = Field(ge=0.0)
    cost_usd: float = Field(ge=0.0, description="Local models cost 0.")


class TraceRecord(StrictModel):
    """Everything recorded about one run: one line in a JSONL trace file.

    Enough is kept here to re-grade or re-analyse the run later without calling any
    model API again.
    """

    run_id: str
    task_id: str
    provider: ProviderName
    model_id: str = Field(description="Exact model ID the API reported, not an alias.")
    temperature: float | None = Field(description="Temperature actually used, if known.")
    harness_git_sha: str
    config: RunConfig
    started_at: datetime
    finished_at: datetime | None = None
    messages: list[dict[str, Any]] = Field(default_factory=list)
    tool_calls: list[ToolCall] = Field(default_factory=list)
    tool_results: list[ToolResult] = Field(default_factory=list)
    final_diff: str = ""
    stop_reason: Literal["finished", "max_steps", "timeout", "spend_cap", "error"] | None = None
    metrics: RunMetrics | None = None

    def to_jsonl(self) -> str:
        """Return this record as a single line of JSON (no trailing newline)."""
        return self.model_dump_json()

    @classmethod
    def from_jsonl(cls, line: str) -> "TraceRecord":
        """Parse one line of a JSONL trace file back into a record."""
        return cls.model_validate_json(line)
