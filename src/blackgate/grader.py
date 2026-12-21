"""Grading: check the agent's patch in a separate, clean container.

Inspect keeps one container for the whole run, so it can't provide a clean one for grading.
This module therefore talks to Docker directly and must not import Inspect. That also lets
it grade any saved patch with no model involved.

The agent never grades itself, and never sees the hidden tests. Grading:

1. Start a clean container from the task image at ``base_commit``.
2. Apply the agent's patch, excluding anything under ``test_paths``
   (``git apply --exclude``), so the agent can't pass by editing tests.
3. Copy in ``hidden_tests/``, only now.
4. Run ``test_cmd``. Pass means the hidden tests and the existing suite both pass.
"""

from pathlib import Path
from typing import Protocol

from pydantic import BaseModel, Field

from blackgate.models import TaskSpec


class GradeResult(BaseModel):
    """Outcome of grading one patch."""

    passed: bool
    patch_applied: bool
    tests_total: int = Field(ge=0)
    tests_passed: int = Field(ge=0)
    tests_passed_ratio: float = Field(ge=0.0, le=1.0)
    output: str = Field(default="", description="Truncated test output, for debugging.")


class Grader(Protocol):
    """What any grader implementation must provide."""

    def grade(self, task: TaskSpec, task_dir: Path, diff: str) -> GradeResult:
        """Grade ``diff`` against ``task``. ``task_dir`` holds ``hidden_tests/``."""
        ...


class DockerGrader:
    """Grader that uses a fresh Docker container per grade. Not implemented yet."""

    def grade(self, task: TaskSpec, task_dir: Path, diff: str) -> GradeResult:
        raise NotImplementedError
