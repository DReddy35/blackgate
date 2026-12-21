# Blackgate: notes for Claude

Blackgate is an open-source evaluation harness for coding agents (repo `blackgate`, CLI `blackgate`, PyPI `blackgate-harness`). Python 3.12+, managed with `uv`, `src/` layout. Apache 2.0.

These invariants are non-negotiable. If a change would break one, stop and ask.

## What Inspect does and what Blackgate owns

[Inspect](https://inspect.aisi.org.uk/) runs the agent: containers, model calls, the agent loop, repeat runs (epochs), limits, logs and retries. Don't rebuild any of that here.

Blackgate owns the five tools (as custom Inspect tools), the grader, the tasks, the review experiment and the failure labels.

## 1. Grading integrity

- The grader is standalone: it talks to Docker directly and never imports Inspect. An Inspect scorer calls it, and `blackgate grade` gives it a saved patch.
- Never grade in the agent's container.
- Before `git diff`, stage untracked files with `git add -N .` (excluding build and cache folders) so new files appear in the patch.
- Apply the patch in a clean container at `base_commit`, excluding `test_paths` (`git apply --exclude`).
- Inject `hidden_tests/` only at grading time. The agent never sees them.

## 2. Sandbox isolation

- A fresh Docker container per attempt (OrbStack locally).
- No network, 600 s timeout, `4g` memory cap. Each agent container has its own compose file, which must set `network_mode: none` and the memory cap itself: Inspect only adds `network_mode: none` to config it generates.
- Task images are pre-built with every dependency baked in; nothing is installed at run time.
- Task images have agent instruction files (`CLAUDE.md`, `AGENTS.md`) stripped out. They can leak the answer, and they are written for one model.

## 3. Fairness and guardrails

- Exactly five tools for every model: `read_file`, `edit_file` (exact text replace), `create_file`, `run_command`, `finish`. Don't add, remove or change one for a single provider, and don't use Inspect's built-in tools instead.
- `max_steps = 30`. Tool output truncated to 8000 chars (head + tail) with our own `truncate_output`, because Inspect keeps only the tail.
- Tool errors (`schema` / `execution`) are logged separately from task failures.

## 4. Traces and scope

- Inspect's eval log is the raw record of each run: messages, tool calls, tokens, timings, model and config. Blackgate adds the final diff, the grade result and the harness git SHA.
- The exact model ID and the temperature actually used must be recorded for every run.
- 5 runs per model per task (Inspect epochs = 5).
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
- Leave the tests for the grader for Dhashin to write, with your help. Don't write them for him.
- Don't merge a change he can't explain.

## Layout

- `src/blackgate/models.py`: Pydantic models (`TaskSpec`, `RunConfig`, `ToolCall`, `ToolResult`, `RunMetrics`, `TraceRecord`) and the v0.1 defaults.
- `src/blackgate/tools.py`: the five tool definitions, tool error types and `truncate_output`.
- `src/blackgate/grader.py`: the grader's Protocol and a `NotImplementedError` stub, to be built next.
- `src/blackgate/trace.py`: JSONL trace read/write.
- `src/blackgate/cli.py`: `blackgate run | grade | report | validate-task`.
- `tasks/`: public tasks; see `tasks/README.md` for the format.
