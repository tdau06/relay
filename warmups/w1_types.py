"""Warm-up 1: types and dataclasses.

The setting for all four warm-ups is a campus print shop. People submit print
jobs, and printers work through them.

Replace each `raise NotImplementedError` and each TODO, then run:

    uv run pytest warmups/test_w1_types.py -x
    uv run basedpyright warmups/w1_types.py
"""

from collections.abc import Iterable
from dataclasses import dataclass
from enum import StrEnum
from typing import Protocol


class JobStatus(StrEnum):
    """1a. A job is queued, printing, done or failed.

    TODO: add the other three. Each value is the lowercase word, as below.
    """

    QUEUED = "queued"


class InvalidTransition(Exception):
    """A job was asked to move to a status it can't reach from where it is."""


@dataclass(frozen=True)
class PrintJob:
    """1b. One print job. It is frozen, so nothing can change it after it's made.

    TODO: add these fields, in this order:
      id       a whole number
      title    text
      pages    a whole number
      status   a JobStatus, QUEUED unless given
      printer  the printer's name, or None (the default) if no printer has it

    TODO: add a `__post_init__` that raises ValueError if pages is below 1.
    """


def start(job: PrintJob, printer: str) -> PrintJob:
    """1c. Return a copy of the job with status PRINTING and the printer's name set.

    Raise InvalidTransition unless the job is QUEUED. You can't assign to a
    frozen dataclass, so look up `dataclasses.replace`.
    """
    raise NotImplementedError


def group_by_status(jobs: Iterable[PrintJob]) -> dict[JobStatus, list[PrintJob]]:
    """1d. Group jobs by status, keeping their order inside each group.

    A status with no jobs should not be in the result.
    """
    raise NotImplementedError


class Printer(Protocol):
    """Anything with a name and a print_job method counts as a Printer.

    Classes don't inherit from this. Matching the shape is enough. That is how
    Relay will swap a fake agent for a real one without the engine noticing.
    """

    @property
    def name(self) -> str: ...

    def print_job(self, job: PrintJob) -> int:
        """Print the job and return the number of pages used."""
        ...


def print_all(printer: Printer, jobs: Iterable[PrintJob]) -> int:
    """1e. Start each job on this printer, print it, and return the total pages used.

    `printer.print_job` must receive the started job, not the queued one.
    """
    raise NotImplementedError


@dataclass(frozen=True)
class Started:
    printer: str


@dataclass(frozen=True)
class Finished:
    pages: int


@dataclass(frozen=True)
class Failed:
    reason: str


type Event = Started | Finished | Failed


def describe(event: Event) -> str:
    """1f. Turn an event into one of these sentences:

        Started(printer="north")      -> "started on north"
        Finished(pages=3)             -> "finished, 3 pages"
        Failed(reason="paper jam")    -> "failed: paper jam"

    Use `match`. End with `case _: assert_never(event)` (from typing). Then
    delete one of your cases and run basedpyright, to see what that line buys you.
    """
    raise NotImplementedError
