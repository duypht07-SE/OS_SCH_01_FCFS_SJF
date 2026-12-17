"""FCFS and non-preemptive SJF scheduling algorithms."""

from src.models import Process, ScheduleResult, Segment


def fcfs(processes: list[Process]) -> ScheduleResult:
    """Schedule processes using arrival time, then input order."""
    if not processes:
        raise ValueError("At least one process is required.")
    ordered = sorted(processes, key=lambda p: (p.arrival, p.order))
    segments: list[Segment] = []
    t = 0
    for p in ordered:
        if t < p.arrival:
            segments.append(Segment(pid="IDLE", start=t, end=p.arrival))
            t = p.arrival
        segments.append(Segment(pid=p.pid, start=t, end=t + p.burst))
        t += p.burst
    return ScheduleResult(algorithm="FCFS", segments=segments, start_time=0, end_time=t)


def sjf_nonpreemptive(processes: list[Process]) -> ScheduleResult:
    """Schedule ready processes by burst, arrival time, then input order."""
    if not processes:
        raise ValueError("At least one process is required.")
    remaining = list(processes)
    segments: list[Segment] = []
    t = 0
    while remaining:
        ready = [p for p in remaining if p.arrival <= t]
        if not ready:
            next_arrival = min(p.arrival for p in remaining)
            segments.append(Segment(pid="IDLE", start=t, end=next_arrival))
            t = next_arrival
            continue
        p = min(ready, key=lambda p: (p.burst, p.arrival, p.order))
        segments.append(Segment(pid=p.pid, start=t, end=t + p.burst))
        t += p.burst
        remaining.remove(p)
    return ScheduleResult(algorithm="SJF", segments=segments, start_time=0, end_time=t)