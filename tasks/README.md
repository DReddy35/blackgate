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
image: blackgate/own-001:v1
image_id: sha256:4c1d…       # the frozen image; optional until it is built
platform: linux/arm64        # optional until it is built
source_commit: 9b7e…         # commit in the original repo; optional, for the record
base_commit: 3f2a…           # commit checked out in the image; full 40-character SHA
base_tree: 77d0…             # tree of base_commit; optional
test_cmd: php artisan test   # the full suite, well inside timeout_seconds
test_paths:                  # agent edits here are discarded before grading
  - tests/
timeout_seconds: 600         # optional, default 600
```

## Two commits, one image

An image built from an export has its own single commit, so the real fix can't be found in the history. That gives a task two commits:

- `source_commit` says where the code came from. It doesn't exist inside the image.
- `base_commit` is the commit inside the image. Diffs are taken from it, and patches are applied to it.

Make the image's commit reproducible: fix the author, committer, message and both dates, so its SHA depends only on the files.

Before applying a patch, check the clean container against `task.yaml`: the image ID, `HEAD`, its tree, and no uncommitted changes. Never take these from the agent's container, where a tag or ref can be moved.

Pin parent images by digest. Packages from `apt` still change between builds, so the built image is what gets frozen, and `image_id` identifies it.

## Rules

- The image must run with `--network=none`: bake every dependency in at build time.
- Strip agent instruction files (`CLAUDE.md`, `AGENTS.md`) before they enter any image layer, including ones that dependencies ship. A file deleted in a later layer is still in the image. They can leak the answer, and they are written for one model.
- Laravel tasks use SQLite or an in-memory database inside the image.
- SWE-bench Verified tasks use the benchmark's official pre-built images instead of a `Dockerfile` built by hand.
- `hidden_tests/` is copied in only by the grader, in a clean container, after the agent's patch is applied.

## Private tasks

Held-out tasks, and any closed-source tasks (such as EziPzi's), live in `private_tasks/` at the repo root, using exactly the same layout. That folder is gitignored and must never be committed or published.
