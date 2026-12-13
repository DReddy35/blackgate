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


def truncate_output(text: str, max_chars: int) -> tuple[str, bool]:
    """Keep the head and tail of ``text`` so the total is at most ``max_chars``.

    Returns the (possibly shortened) text and whether anything was cut. Not implemented
    yet.
    """
    raise NotImplementedError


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
