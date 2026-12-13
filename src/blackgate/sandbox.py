"""The sandbox: one fresh Docker container per attempt.

Each container runs with ``--network=none``, a memory cap and a time limit, from a task
image that already has every dependency installed. OrbStack provides Docker locally.
"""

from typing import Protocol

from pydantic import BaseModel

from blackgate.models import RunConfig, TaskSpec


class ExecResult(BaseModel):
    """Result of running one command in the sandbox."""

    exit_code: int
    stdout: str
    stderr: str
    truncated: bool = False
    timed_out: bool = False


class SandboxHandle(BaseModel):
    """Identifies a running sandbox container."""

    container_id: str
    task_id: str


class Sandbox(Protocol):
    """What any sandbox implementation must provide.

    A Protocol is a type-checking contract: any class with these methods counts as a
    ``Sandbox``, without having to inherit from this one.
    """

    def create(self, task: TaskSpec, config: RunConfig) -> SandboxHandle:
        """Start a fresh container from ``task.image`` with no network and capped memory."""
        ...

    def exec(self, handle: SandboxHandle, command: str, timeout_seconds: int) -> ExecResult:
        """Run ``command`` in the container; truncate stdout and stderr (head + tail)."""
        ...

    def extract_diff(self, handle: SandboxHandle) -> str:
        """Return the agent's changes as a patch.

        Runs ``git add -N .`` first so new files show up in ``git diff``, excluding
        build and cache folders.
        """
        ...

    def teardown(self, handle: SandboxHandle) -> None:
        """Stop and remove the container."""
        ...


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


class DockerSandbox:
    """Sandbox backed by the local Docker CLI. Not implemented yet."""

    def create(self, task: TaskSpec, config: RunConfig) -> SandboxHandle:
        raise NotImplementedError

    def exec(self, handle: SandboxHandle, command: str, timeout_seconds: int) -> ExecResult:
        raise NotImplementedError

    def extract_diff(self, handle: SandboxHandle) -> str:
        raise NotImplementedError

    def teardown(self, handle: SandboxHandle) -> None:
        raise NotImplementedError
