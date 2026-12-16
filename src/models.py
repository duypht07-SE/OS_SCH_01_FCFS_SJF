"""Shared immutable data models for the scheduling simulator."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Process:
    pid: str
    arrival: int
    burst: int
    order: int


@dataclass(frozen=True)
class Segment:
    pid: str  # "IDLE" is reserved for an idle CPU segment.
    start: int
    end: int


@dataclass(frozen=True)
class ScheduleResult:
    algorithm: str  # "FCFS" or "SJF"
    segments: list[Segment]
    start_time: int  # Always 0 for a non-empty workload.
    end_time: int  # Completion time of the final segment.


@dataclass(frozen=True)
class ProcessMetrics:
    pid: str
    arrival: int
    burst: int
    start: int
    completion: int
    waiting: int
    turnaround: int
    response: int


@dataclass(frozen=True)
class Summary:
    avg_waiting: float
    avg_turnaround: float
    avg_response: float
    cpu_utilization: float | None = None
    throughput: float | None = None
    context_switches: int | None = None
