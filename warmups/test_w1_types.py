from dataclasses import FrozenInstanceError

import pytest

from warmups.w1_types import (
    Failed,
    Finished,
    InvalidTransition,
    JobStatus,
    PrintJob,
    Started,
    describe,
    group_by_status,
    print_all,
    start,
)


def test_1a_statuses() -> None:
    assert [status.value for status in JobStatus] == ["queued", "printing", "done", "failed"]


def test_1b_defaults() -> None:
    job = PrintJob(id=1, title="essay", pages=3)
    assert (job.status, job.printer) == (JobStatus.QUEUED, None)
    assert job == PrintJob(1, "essay", 3, JobStatus.QUEUED, None)


def test_1b_cannot_be_changed() -> None:
    job = PrintJob(id=1, title="essay", pages=3)
    with pytest.raises(FrozenInstanceError):
        job.pages = 4  # pyright: ignore[reportAttributeAccessIssue]


@pytest.mark.parametrize("pages", [0, -1])
def test_1b_rejects_bad_page_counts(pages: int) -> None:
    with pytest.raises(ValueError):
        PrintJob(id=1, title="essay", pages=pages)


def test_1c_start_returns_a_changed_copy() -> None:
    job = PrintJob(id=1, title="essay", pages=3)
    assert start(job, "north") == PrintJob(1, "essay", 3, JobStatus.PRINTING, "north")
    assert job.status is JobStatus.QUEUED


@pytest.mark.parametrize("status", ["printing", "done", "failed"])
def test_1c_only_queued_jobs_start(status: str) -> None:
    job = PrintJob(id=1, title="essay", pages=3, status=JobStatus(status))
    with pytest.raises(InvalidTransition):
        start(job, "north")


def test_1d_groups_in_order() -> None:
    first = PrintJob(1, "a", 1)
    second = PrintJob(2, "b", 1, JobStatus("done"))
    third = PrintJob(3, "c", 1)
    # A generator, because the function promises to take any iterable.
    jobs = (job for job in [first, second, third])
    assert group_by_status(jobs) == {
        JobStatus.QUEUED: [first, third],
        JobStatus("done"): [second],
    }


def test_1d_no_jobs() -> None:
    assert group_by_status([]) == {}


class FakePrinter:
    """Matches the Printer protocol without inheriting from it."""

    def __init__(self, name: str) -> None:
        self.name = name
        self.seen: list[PrintJob] = []

    def print_job(self, job: PrintJob) -> int:
        self.seen.append(job)
        return job.pages + 1  # a cover sheet


def test_1e_prints_started_jobs_and_adds_up_pages() -> None:
    printer = FakePrinter("north")
    jobs = [PrintJob(1, "a", 2), PrintJob(2, "b", 5)]
    assert print_all(printer, jobs) == 9
    assert [job.id for job in printer.seen] == [1, 2]
    assert all(job.status.value == "printing" for job in printer.seen)
    assert all(job.printer == "north" for job in printer.seen)


def test_1f_describes_each_event() -> None:
    assert describe(Started("north")) == "started on north"
    assert describe(Finished(3)) == "finished, 3 pages"
    assert describe(Failed("paper jam")) == "failed: paper jam"
