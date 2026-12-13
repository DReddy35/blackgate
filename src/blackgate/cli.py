"""Command-line interface: ``blackgate run | grade | report | validate-task``.

Uses the standard library's ``argparse``. Each subcommand is a stub for now and exits
with status 2 and a "not implemented" message.
"""

import argparse
import sys
from collections.abc import Callable, Sequence

from blackgate import __version__

Handler = Callable[[argparse.Namespace], int]


def _not_implemented(command: str) -> Handler:
    """Return a handler that reports ``command`` isn't built yet."""

    def handler(args: argparse.Namespace) -> int:
        print(f"blackgate {command}: not implemented yet", file=sys.stderr)
        return 2

    return handler


def build_parser() -> argparse.ArgumentParser:
    """Build the argument parser with every subcommand and its options."""
    parser = argparse.ArgumentParser(
        prog="blackgate",
        description="An open-source evaluation harness for coding agents.",
    )
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    subparsers = parser.add_subparsers(dest="command", metavar="COMMAND")

    run = subparsers.add_parser("run", help="Run a model on one or more tasks.")
    run.add_argument("task", nargs="+", help="Task directory or directories.")
    run.add_argument("--provider", required=True, choices=["anthropic", "openai", "ollama"])
    run.add_argument("--model", required=True, help="Model ID to run.")
    run.add_argument("--runs", type=int, default=5, help="Runs per task (default: 5).")
    run.set_defaults(handler=_not_implemented("run"))

    grade = subparsers.add_parser("grade", help="Re-grade saved traces.")
    grade.add_argument("trace", nargs="+", help="JSONL trace file or files.")
    grade.set_defaults(handler=_not_implemented("grade"))

    report = subparsers.add_parser("report", help="Summarise results into a table.")
    report.add_argument("runs_dir", help="Folder of run output, e.g. runs/.")
    report.set_defaults(handler=_not_implemented("report"))

    validate = subparsers.add_parser("validate-task", help="Check a task directory is valid.")
    validate.add_argument("task_dir", help="Task directory containing task.yaml.")
    validate.set_defaults(handler=_not_implemented("validate-task"))

    return parser


def main(argv: Sequence[str] | None = None) -> int:
    """Parse ``argv`` (or the real command line) and run the chosen subcommand.

    Returns the process exit status. With no subcommand, prints help and returns 1.
    """
    parser = build_parser()
    args = parser.parse_args(argv)
    handler: Handler | None = getattr(args, "handler", None)
    if handler is None:
        parser.print_help()
        return 1
    return handler(args)


if __name__ == "__main__":
    sys.exit(main())
