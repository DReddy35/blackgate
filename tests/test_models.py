from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import pytest
import yaml
from pydantic import ValidationError

from blackgate.models import (
    RunConfig,
    RunMetrics,
    TaskSpec,
    ToolCall,
    ToolResult,
    TraceRecord,
)
from blackgate.trace import append_trace, read_traces

TASK_YAML = """
id: own-001
source: own
language: php
difficulty: medium
type: bug
image: blackgate/own-001:latest
base_commit: 3f2a1b9c0d4e5f60718293a4b5c6d7e8f9012345
test_cmd: php artisan test
test_paths:
  - tests/
"""


def make_trace(run_id: str = "run-1") -> TraceRecord:
    return TraceRecord(
        run_id=run_id,
        task_id="own-001",
        provider="anthropic",
        model_id="claude-opus-5-5",
        temperature=1.0,
        harness_git_sha="abc1234",
        config=RunConfig(model="claude-opus-5-5", provider="anthropic"),
        started_at=datetime(2027, 1, 10, 9, 0, tzinfo=UTC),
        messages=[{"role": "user", "content": "Fix the bug."}],
        tool_calls=[ToolCall(id="c1", name="read_file", arguments={"path": "app.php"})],
        tool_results=[ToolResult(call_id="c1", output="<?php", truncated=False)],
        final_diff="diff --git a/app.php b/app.php\n",
        stop_reason="finished",
        metrics=RunMetrics(
            passed=True,
            tests_passed_ratio=1.0,
            steps=3,
            tool_calls=1,
            tool_errors=0,
            tokens_in=1200,
            tokens_out=300,
            duration_seconds=42.5,
            cost_usd=0.02,
        ),
    )


def test_task_spec_loads_from_yaml() -> None:
    data: dict[str, Any] = yaml.safe_load(TASK_YAML)
    task = TaskSpec.model_validate(data)
    assert task.id == "own-001"
    assert task.test_paths == ["tests/"]
    assert task.timeout_seconds == 600


def test_task_spec_rejects_unknown_fields() -> None:
    data: dict[str, Any] = yaml.safe_load(TASK_YAML)
    data["hiden_tests"] = "typo"
    with pytest.raises(ValidationError):
        TaskSpec.model_validate(data)


def test_task_spec_identities_are_optional_until_the_image_is_built() -> None:
    task = TaskSpec.model_validate(yaml.safe_load(TASK_YAML))
    assert (task.image_id, task.platform, task.source_commit, task.base_tree) == (None,) * 4


def test_task_spec_keeps_source_and_base_commits_apart() -> None:
    data: dict[str, Any] = yaml.safe_load(TASK_YAML)
    data |= {
        "image_id": "sha256:" + "a" * 64,
        "platform": "linux/arm64",
        "source_commit": "b" * 40,
        "base_tree": "c" * 40,
    }
    task = TaskSpec.model_validate(data)
    assert task.source_commit == "b" * 40
    assert task.base_commit == data["base_commit"]


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("base_commit", "3f2a1b9"),
        ("base_commit", "main"),
        ("source_commit", "3f2a1b9"),
        ("base_tree", "3f2a1b9"),
        ("image_id", "blackgate/own-001:latest"),
        ("image_id", "a" * 64),
    ],
)
def test_task_spec_rejects_ambiguous_identities(field: str, value: str) -> None:
    data: dict[str, Any] = yaml.safe_load(TASK_YAML)
    data[field] = value
    with pytest.raises(ValidationError):
        TaskSpec.model_validate(data)


def test_task_spec_rejects_unknown_difficulty() -> None:
    data: dict[str, Any] = yaml.safe_load(TASK_YAML)
    data["difficulty"] = "trivial"
    with pytest.raises(ValidationError):
        TaskSpec.model_validate(data)


def test_run_config_defaults_match_design() -> None:
    config = RunConfig(model="gemma4:12b", provider="ollama")
    assert config.max_steps == 30
    assert config.timeout_seconds == 600
    assert config.memory_limit == "4g"
    assert config.max_output_chars == 8000
    assert config.temperature is None


def test_trace_record_round_trips_through_one_jsonl_line() -> None:
    record = make_trace()
    line = record.to_jsonl()
    assert "\n" not in line
    assert TraceRecord.from_jsonl(line) == record


def test_trace_file_round_trip(tmp_path: Path) -> None:
    path = tmp_path / "runs" / "traces.jsonl"
    records = [make_trace("run-1"), make_trace("run-2")]
    for record in records:
        append_trace(path, record)
    assert list(read_traces(path)) == records
