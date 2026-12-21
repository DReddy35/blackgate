# Tasks

Each task is a directory with this layout:

```
tasks/<task-id>/
├── task.yaml       # metadata, validated as TaskSpec (src/blackgate/models.py)
├── task.md         # the prompt the agent sees, written like a real ticket
├── Dockerfile      # builds the task image with every dependency installed
└── hidden_tests/   # tests the agent never sees; added only at grading time
```

## `task.yaml`

```yaml
id: own-001
source: own                  # own | swe-bench-verified
language: php
difficulty: medium           # easy | medium | hard
type: bug
image: blackgate/own-001:latest
base_commit: 3f2a1b9
test_cmd: php artisan test   # aim for under 30 seconds
test_paths:                  # agent edits here are discarded before grading
  - tests/
timeout_seconds: 600         # optional, default 600
```

## Rules

- The image must run with `--network=none`: bake every dependency in at build time.
- Strip agent instruction files (`CLAUDE.md`, `AGENTS.md`) from the image. They can leak the answer, and they are written for one model.
- Laravel tasks use SQLite or an in-memory database inside the image.
- SWE-bench Verified tasks use the benchmark's official pre-built images instead of a `Dockerfile` built by hand.
- `hidden_tests/` is copied in only by the grader, in a clean container, after the agent's patch is applied.

## Private tasks

Held-out tasks, and any closed-source tasks (such as EziPzi's), live in `private_tasks/` at the repo root, using exactly the same layout. That folder is gitignored and must never be committed or published.
