import re

import pytest

from blackgate.sandbox import truncate_output


def test_short_text_is_unchanged() -> None:
    assert truncate_output("hello", 100) == ("hello", False)


def test_text_exactly_at_the_limit_is_unchanged() -> None:
    text = "x" * 50
    assert truncate_output(text, 50) == (text, False)


def test_empty_text_is_unchanged() -> None:
    assert truncate_output("", 10) == ("", False)


@pytest.mark.parametrize("length", [101, 500, 8001, 100_000])
def test_long_text_keeps_head_and_tail_within_the_limit(length: int) -> None:
    # Digits make it easy to see which part of the text survived.
    text = "".join(str(i % 10) for i in range(length))
    max_chars = 100

    result, truncated = truncate_output(text, max_chars)

    assert truncated
    assert len(result) <= max_chars
    match = re.search(r"\n\[\.\.\. (\d+) characters truncated \.\.\.\]\n", result)
    assert match is not None
    head, tail = result[: match.start()], result[match.end() :]
    assert text.startswith(head)
    assert text.endswith(tail)
    assert head and tail
    # The marker reports exactly how many characters were dropped.
    assert int(match.group(1)) == len(text) - len(head) - len(tail)


def test_limit_too_small_for_the_marker_keeps_the_start() -> None:
    assert truncate_output("abcdefghij" * 10, 5) == ("abcde", True)


@pytest.mark.parametrize("max_chars", [0, -1])
def test_non_positive_limit_is_rejected(max_chars: int) -> None:
    with pytest.raises(ValueError):
        truncate_output("anything", max_chars)
