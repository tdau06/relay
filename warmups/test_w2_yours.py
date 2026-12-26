"""Warm-up 2: write tests that catch bugs.

Test `parse_duration` and `Stopwatch` from w2_code.py. Their docstrings say what
they promise. First, make your tests pass on the correct code:

    uv run pytest warmups/test_w2_yours.py

Then see whether they catch bugs. This runs your tests against 10 broken copies
of the code, and you want all 10 caught:

    uv run python -m warmups.check_w2

Things to use:
  - `@pytest.mark.parametrize` for a table of inputs and expected results
  - `pytest.raises` for errors
  - a `@pytest.fixture` that builds a Stopwatch with a FakeClock. No sleeping!
"""

import pytest

from warmups.w2_code import Stopwatch, parse_duration


class FakeClock:
    """A clock that only moves when a test moves it."""

    def __init__(self) -> None:
        self.now = 100.0

    def __call__(self) -> float:
        return self.now


# An example to start from. Turn it into a parametrized test with more rows.
def test_parses_seconds() -> None:
    assert parse_duration("45s") == 45


def test_rejects_words() -> None:
    with pytest.raises(ValueError):
        parse_duration("soon")


def test_new_stopwatch_reads_zero() -> None:
    assert Stopwatch(FakeClock()).elapsed() == 0
