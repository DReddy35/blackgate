# Blackgate: notes for Claude

Blackgate is an open-source evaluation harness for coding agents (repo `blackgate`, CLI `blackgate`, PyPI `blackgate-harness`). Python 3.12+, managed with `uv`, `src/` layout. Apache 2.0.

These invariants are non-negotiable. If a change would break one, stop and ask.

## 1. Grading integrity

- Never grade in the agent's container.
- Before `git diff`, stage untracked files with `git add -N .` (excluding build and cache folders) so new files appear in the patch.
- Apply the patch in a clean container at `base_commit`, excluding `test_paths` (`git apply --exclude`).
- Inject `hidden_tests/` only at grading time. The agent never sees them.

## 2. Sandbox isolation

- A fresh Docker container per attempt (OrbStack locally).
- `--network=none`, 600 s timeout, `4g` memory cap.
- Task images are pre-built with every dependency baked in; nothing is installed at run time.

## 3. Fairness and guardrails

- Exactly five tools for every model: `read_file`, `edit_file` (exact text replace), `create_file`, `run_command`, `finish`. Don't add, remove or change one for a single provider.
- `max_steps = 30`. Tool output truncated to 8000 chars (head + tail).
- Tool errors (`schema` / `execution`) are logged separately from task failures.

## 4. Traces and scope

- A raw JSONL trace per run, with the exact model ID, temperature actually used and the harness git SHA.
- 5 runs per model per task.
- The AI judge is deferred to v0.5. Don't add it in v0.1.

## 5. Privacy

`private_tasks/` (including any EziPzi tasks, which are closed source), `runs/` and `.env` stay gitignored. Never commit, print or quote their contents anywhere public.

## 6. Checks before finishing any change

```bash
uv run ruff check . && uv run mypy src tests && uv run pytest
```

Run only the test files a change touches while working; one process, no parallel runs.

## 7. Learning mode

Dhashin is learning Python through this repo.

- Explain every non-trivial function in plain words when you write it.
- Leave the tests for the grader and runner for Dhashin to write, with your help. Don't write them for him.
- Don't merge a change he can't explain.

## Layout

- `src/blackgate/models.py`: Pydantic models (`TaskSpec`, `RunConfig`, `ToolCall`, `ToolResult`, `RunMetrics`, `TraceRecord`) and the v0.1 defaults.
- `src/blackgate/tools.py`: the five tool definitions and tool error types.
- `src/blackgate/sandbox.py`, `providers.py`, `grader.py`, `runner.py`: Protocols plus `NotImplementedError` stubs, to be built in small PRs.
- `src/blackgate/trace.py`: JSONL trace read/write.
- `src/blackgate/cli.py`: `blackgate run | grade | report | validate-task`.
- `tasks/`: public tasks; see `tasks/README.md` for the format.
