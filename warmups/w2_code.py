"""Warm-up 2: this code is finished and correct. You write its tests.

Write them in test_w2_yours.py. See the instructions there.
"""

import re
from collections.abc import Callable

_DURATION = re.compile(r"(?:(\d+)h)?(?:(\d+)m)?(?:(\d+)s)?")


def parse_duration(text: str) -> int:
    """Turn text such as "1h30m", "45s" or "2h5s" into a number of seconds.

    Units must be in the order h, m, s, and each appears at most once. Spaces
    around the text are ignored. Anything else, including "", is a ValueError.
    """
    text = text.strip()
    match = _DURATION.fullmatch(text)
    if match is None or text == "":
        raise ValueError(f"not a duration: {text!r}")
    hours, minutes, seconds = (int(part or 0) for part in match.groups())
    return hours * 3600 + minutes * 60 + seconds


class Stopwatch:
    """Adds up time across several start/stop pairs.

    It takes the clock as an argument, so a test can pass a fake one and never
    has to sleep. A clock is any function that returns the time in seconds.
    """

    def __init__(self, clock: Callable[[], float]) -> None:
        self._clock = clock
        self._total = 0.0
        self._started_at: float | None = None

    def start(self) -> None:
        """Start timing. Raises RuntimeError if already running."""
        if self._started_at is not None:
            raise RuntimeError("already running")
        self._started_at = self._clock()

    def stop(self) -> None:
        """Stop timing. Raises RuntimeError if not running."""
        if self._started_at is None:
            raise RuntimeError("not running")
        self._total += self._clock() - self._started_at
        self._started_at = None

    def elapsed(self) -> float:
        """Total time so far, including the current run if there is one."""
        if self._started_at is None:
            return self._total
        return self._total + self._clock() - self._started_at
