# Blackgate

An open-source evaluation harness for coding agents.

I'm building Blackgate to test coding agents on real, multi-file maintenance bugs from production apps rather than synthetic benchmarks. Public benchmarks are useful as a reference point, but models often memorise them. Blackgate pairs a small set of SWE-bench Verified tasks with uncontaminated bugs pulled from my own shipped apps, plus a private held-out set that stays off the internet.

## How it works

Each task runs inside a fresh Docker container with `--network=none`, a memory cap, and a 10-minute time limit. Every model gets the same fixed set of five tools (`read_file`, `edit_file`, `create_file`, `run_command`, `finish`) so comparisons stay fair.

When a run finishes or hits a limit, Blackgate extracts the agent's diff, applies it inside a separate clean container at the task's base commit (resetting any test files the agent touched), and runs both the existing test suite and a hidden test suite the agent never saw.

Every run saves a raw JSONL trace—messages, tool calls, tool errors, tokens, latency, cost, model ID, and final diff—so results can be re-graded and analysed later without re-running API calls. Each model runs five times per task to measure pass rate and variance, not just single lucky runs.

## Status

v0.1 is in progress. The first milestone is a results table across five tasks (three bugs from my own production apps and two SWE-bench Verified tasks) tested against Claude, OpenAI, and local `gemma4:12b` via Ollama, targeting 10 January 2027.

## Licence

Apache License 2.0
