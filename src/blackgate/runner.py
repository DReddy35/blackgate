"""The run loop: one model, one task, one attempt.

The loop sends the conversation to the model, executes the tool calls it asks for in the
sandbox, and stops on the first of: the model calls ``finish``, ``max_steps`` is reached,
the time limit runs out, or the spend cap would be exceeded. Then it extracts the diff,
grades it and writes the trace.
"""

from pathlib import Path

from blackgate.grader import Grader
from blackgate.models import RunConfig, TaskSpec, TraceRecord
from blackgate.providers import Provider
from blackgate.sandbox import Sandbox

MAX_RUN_COST_ENV = "BLACKGATE_MAX_RUN_COST_USD"
MAX_BATCH_COST_ENV = "BLACKGATE_MAX_BATCH_COST_USD"


class SpendCapExceeded(Exception):
    """Raised when a run or batch would go over its spend cap."""


def spend_cap_from_env(name: str) -> float | None:
    """Read a spend cap in US dollars from the environment variable ``name``.

    Returns None when the variable is unset or empty (no cap). Not implemented yet:
    it should also reject values that aren't positive numbers.
    """
    raise NotImplementedError


def run_task(
    task: TaskSpec,
    task_dir: Path,
    config: RunConfig,
    provider: Provider,
    sandbox: Sandbox,
    grader: Grader,
) -> TraceRecord:
    """Run one attempt of ``provider`` on ``task`` and return the full trace.

    Not implemented yet.
    """
    raise NotImplementedError
