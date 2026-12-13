"""Read and write JSONL trace files.

JSONL means one JSON object per line. Appending a run is just writing one more line, and
a half-written file still has every earlier line intact.
"""

from collections.abc import Iterator
from pathlib import Path

from blackgate.models import TraceRecord


def append_trace(path: Path, record: TraceRecord) -> None:
    """Append one record to ``path`` as a new line, creating the file and folders if needed."""
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8") as f:
        f.write(record.to_jsonl() + "\n")


def read_traces(path: Path) -> Iterator[TraceRecord]:
    """Yield each record in ``path`` in order, skipping blank lines.

    This is a generator: it reads one line at a time, so large trace files aren't loaded
    into memory all at once.
    """
    with path.open(encoding="utf-8") as f:
        for line in f:
            if line.strip():
                yield TraceRecord.from_jsonl(line)
