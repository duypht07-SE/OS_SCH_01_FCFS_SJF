
"""Scheduling trace construction and CSV export."""

import csv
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
    """Convert every schedule segment, including IDLE, into trace rows."""
    if not result.segments:
        raise ValueError("Schedule result must contain at least one segment.")

    rows = []

    for segment in result.segments:
        if segment.end <= segment.start:
            raise ValueError(
                f"Invalid segment for '{segment.pid}': end must be greater than start."
            )

        rows.append(
            TraceRow(
                algorithm=result.algorithm,
                pid=segment.pid,
                start=segment.start,
                end=segment.end,
                duration=segment.end - segment.start,
            )
        )

    return rows


def write_trace(path: str | Path, result: ScheduleResult) -> None:
    """Write the complete schedule trace to a CSV file."""
    rows = build_trace(result)

    with open(path, "w", newline="", encoding="utf-8-sig") as csvfile:
        writer = csv.writer(csvfile)

        writer.writerow([
            "algorithm",
            "pid",
            "start",
            "end",
            "duration",
        ])

        for row in rows:
            writer.writerow([
                row.algorithm,
                row.pid,
                row.start,
                row.end,
                row.duration,
            ])
