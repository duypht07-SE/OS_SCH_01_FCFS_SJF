"""CSV input validation and output writers. Implementation is pending."""

from pathlib import Path

from src.models import Process, ProcessMetrics, ScheduleResult, Summary


def read_processes(path: str | Path) -> list[Process]:
    """Read and validate processes from a CSV file."""
    raise NotImplementedError


def write_metrics(
    path: str | Path,
    result: ScheduleResult,
    metrics: list[ProcessMetrics],
) -> None:
    """Write per-process metrics to CSV."""
    raise NotImplementedError


def write_summary(
    path: str | Path,
    result: ScheduleResult,
    summary: Summary,
) -> None:
    """Write aggregate metrics to CSV."""
    raise NotImplementedError
