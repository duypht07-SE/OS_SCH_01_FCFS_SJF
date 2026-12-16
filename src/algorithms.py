"""FCFS and non-preemptive SJF scheduling algorithms. Implementation is pending."""

from src.models import Process, ScheduleResult


def fcfs(processes: list[Process]) -> ScheduleResult:
    """Schedule processes using arrival time, then input order."""
    if not processes:
        raise ValueError("At least one process is required.")
    raise NotImplementedError


def sjf_nonpreemptive(processes: list[Process]) -> ScheduleResult:
    """Schedule ready processes by burst, arrival time, then input order."""
    if not processes:
        raise ValueError("At least one process is required.")
    raise NotImplementedError
