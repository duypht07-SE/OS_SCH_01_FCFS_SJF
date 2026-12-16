"""Scheduling trace construction and CSV export. Implementation is pending."""

from dataclasses import dataclass
from pathlib import Path

from src.models import ScheduleResult


@dataclass(frozen=True)
class TraceRow:
    algorithm: str
    pid: str
    start: int
    end: int
    duration: int


def build_trace(result: ScheduleResult) -> list[TraceRow]:
    """Convert schedule segments into trace rows."""
    raise NotImplementedError


def write_trace(path: str | Path, result: ScheduleResult) -> None:
    """Write the schedule trace to CSV."""
    raise NotImplementedError
