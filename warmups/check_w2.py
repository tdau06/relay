"""Run your warm-up 2 tests against broken copies of w2_code.py.

Reading the list below spoils the exercise, so try without it first.
"""

import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).parent
TESTS = "test_w2_yours.py"

# (text to replace, replacement, hint)
BUGS = [
    ("hours * 3600", "hours * 60", "parse_duration: is every unit checked?"),
    ("+ seconds", "", "parse_duration: is every unit checked in a combination?"),
    ("text = text.strip()", "", "parse_duration: read the docstring's third sentence."),
    (' or text == ""', "", "parse_duration: what about the smallest input?"),
    ("_DURATION.fullmatch", "_DURATION.match", "parse_duration: valid text, then junk?"),
    ("self._total +=", "self._total =", "Stopwatch: more than one start/stop pair?"),
    (
        "        return self._total + self._clock()",
        "        return self._clock()",
        "elapsed(): a second run?",
    ),
    (
        "        return self._total + self._clock() - self._started_at",
        "        return self._total",
        "elapsed(): what does it say while running?",
    ),
    ('raise RuntimeError("already running")', "pass", "Stopwatch: misuse of start()?"),
    ('raise RuntimeError("not running")', "return", "Stopwatch: misuse of stop()?"),
]


def tests_pass(source: str) -> bool:
    """Run the tests in a temporary folder, with `source` as w2_code.py."""
    with tempfile.TemporaryDirectory() as folder:
        package = Path(folder) / "warmups"
        package.mkdir()
        (package / "__init__.py").touch()
        (package / "w2_code.py").write_text(source)
        shutil.copy(HERE / TESTS, package / TESTS)
        result = subprocess.run(
            [sys.executable, "-m", "pytest", "-q", "-x", "-p", "no:cacheprovider", "warmups"],
            cwd=folder,
            env={**os.environ, "PYTHONPATH": folder},
            capture_output=True,
            text=True,
        )
    if result.returncode not in (0, 1):  # pytest itself had a problem
        sys.exit(result.stdout + result.stderr)
    return result.returncode == 0


def main() -> None:
    source = (HERE / "w2_code.py").read_text()
    if not tests_pass(source):
        sys.exit(f"Your tests fail on the correct code. Run: uv run pytest warmups/{TESTS}")

    caught = 0
    for number, (old, new, hint) in enumerate(BUGS, start=1):
        if source.count(old) != 1:
            sys.exit(f"Bug {number} no longer fits w2_code.py. Undo your changes to that file.")
        if tests_pass(source.replace(old, new)):
            print(f"Bug {number:2}  MISSED   hint: {hint}")
        else:
            caught += 1
            print(f"Bug {number:2}  caught")
    print(f"\n{caught} of {len(BUGS)} caught")
    sys.exit(caught != len(BUGS))


if __name__ == "__main__":
    main()
