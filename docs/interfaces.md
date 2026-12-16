# Interfaces — OS_SCH_01

## 1. Scope

- Topic: FCFS and non-preemptive SJF CPU scheduling.
- Language: Python 3.10 or later.
- GUI: Tkinter.
- Every module uses the shared types and function signatures below. Discuss interface changes with the whole group and update this document before changing code.

## 2. Shared data types

```python
from dataclasses import dataclass
from pathlib import Path

@dataclass(frozen=True)
class Process:
    pid: str
    arrival: int
    burst: int
    order: int  # Data-row order after blank rows are skipped, starting at 0.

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
    cpu_utilization: float | None = None  # Percentage from 0 to 100; optional at Checkpoint 01.
    throughput: float | None = None  # Processes per time unit.
    context_switches: int | None = None  # Optional at Checkpoint 01.
```

## 3. Data and CSV rules

- Required header: `pid,arrival,burst`.
- Skip blank rows. Assign `order` to remaining data rows in file order, starting at 0.
- `pid` must be non-empty and unique, compared case-insensitively.
- `pid` must not equal `IDLE`, compared case-insensitively; that label is reserved for idle segments.
- `arrival` must be an integer greater than or equal to zero.
- `burst` must be a positive integer.
- An empty file, missing/incorrect header, invalid value, duplicate PID, or reserved PID raises `ValueError` with a clear message. Do not silently repair input.
- A CSV containing only the header row and no data rows also raises `ValueError`.
- `read_processes()` returns processes in file order with `order` assigned.
- CSV output writers include the algorithm name in their output.

## 4. Tie-breaking and scheduling

### FCFS

- Sort by `(arrival, order)`.
- If arrival times are equal, lower input order runs first.

```text
ordered = sort(processes, key=(arrival, order))
t = 0
for p in ordered:
    if t < p.arrival:
        add IDLE segment from t to p.arrival
        t = p.arrival
    add process segment from t to t + p.burst
    t = t + p.burst
```

### Non-preemptive SJF

- Among processes that have arrived and have not run, choose the minimum `(burst, arrival, order)`.
- Once selected, a process runs to completion without preemption.

```text
remaining = list(processes)
t = 0
while remaining:
    ready = [p for p in remaining if p.arrival <= t]
    if ready is empty:
        next_arrival = min(p.arrival for p in remaining)
        add IDLE segment from t to next_arrival
        t = next_arrival
        continue
    p = min(ready, key=(burst, arrival, order))
    add process segment from t to t + p.burst
    t = t + p.burst
    remove p from remaining
```

### Idle CPU

- Represent CPU idle time as `Segment(pid="IDLE", start, end)`.
- Start simulation at `t = 0`; if the first process arrives later, include an idle segment from 0 to that arrival.
- Do not create adjacent `IDLE` segments; merge them.

### `ScheduleResult` invariants

- `segments` is non-empty for every valid scheduling result.
- Segments are ordered, contiguous, and do not overlap.
- `segments[0].start == start_time == 0`.
- `end_time` equals the end of the final segment and the maximum completion time.
- Each real process PID appears in exactly one segment because both algorithms are non-preemptive.
- No two `IDLE` segments are adjacent.
- Calling either scheduling algorithm with an empty process list raises `ValueError`.

## 5. Metrics

- `start` is the start time of the process segment.
- `completion` is the end time of the process segment.
- `turnaround = completion - arrival`.
- `waiting = turnaround - burst`.
- `response = start - arrival`.
- For these non-preemptive algorithms, `response == waiting`.
- Round averages to two decimal places; keep per-process values as integers.
- Return process metrics in ascending `order`.
- If a process has no matching schedule segment, raise `ValueError`.
- `cpu_utilization`, `throughput`, and `context_switches` may be `None` at Checkpoint 01; M3 will define them before implementation if included.
- Calling `compute_metrics()` or `summarize()` with an empty list raises `ValueError`.
- `compute_metrics()` returns rows in ascending `order`, regardless of schedule execution order.

## 6. Functions and module ownership

### `models.py` — M1

Contains `Process`, `Segment`, `ScheduleResult`, `ProcessMetrics`, and `Summary`.

### `csv_io.py` — M1

```python
def read_processes(path: str | Path) -> list[Process]: ...
def write_metrics(
    path: str | Path,
    result: ScheduleResult,
    metrics: list[ProcessMetrics],
) -> None: ...
def write_summary(
    path: str | Path,
    result: ScheduleResult,
    summary: Summary,
) -> None: ...
```

### `algorithms.py` — M2

```python
def fcfs(processes: list[Process]) -> ScheduleResult: ...
def sjf_nonpreemptive(processes: list[Process]) -> ScheduleResult: ...
```

Both functions raise `ValueError` for an empty process list and return a result that follows the stated invariants.

### `metrics.py` — M3

```python
def compute_metrics(
    processes: list[Process],
    result: ScheduleResult,
) -> list[ProcessMetrics]: ...
def summarize(
    metrics: list[ProcessMetrics],
    result: ScheduleResult,
) -> Summary: ...
```

Both functions raise `ValueError` for an empty input list.

### `trace.py` — M3

```python
from dataclasses import dataclass
from pathlib import Path

@dataclass(frozen=True)
class TraceRow:
    algorithm: str
    pid: str
    start: int
    end: int
    duration: int

def build_trace(result: ScheduleResult) -> list[TraceRow]: ...
def write_trace(path: str | Path, result: ScheduleResult) -> None: ...
```

### `gantt.py` — M4

```python
from dataclasses import dataclass

@dataclass(frozen=True)
class GanttBlock:
    segment: Segment
    x: float
    width: float

def compute_gantt_layout(
    segments: list[Segment],
    total_width: float,
) -> list[GanttBlock]: ...
```

Raise `ValueError` when `total_width <= 0`, `segments` is empty, or `segments[-1].end <= 0`. Let `scale = total_width / segments[-1].end`; then `x = start * scale` and `width = (end - start) * scale`. Idle segments use the same calculation.

### `gui.py` — M4

- Use `csv_io.read_processes()` from M1; do not parse CSV in the GUI.
- Call `algorithms.fcfs()`, `algorithms.sjf_nonpreemptive()`, `metrics.compute_metrics()`, `metrics.summarize()`, and `gantt.compute_gantt_layout()`.
- Catch `ValueError` and show a clear message without crashing.
- Expose `run_app() -> None` for the entry point.

### `main.py` — M1

```python
from src.gui import run_app

if __name__ == "__main__":
    run_app()
```

## 7. Module dependencies

```text
models.py      (no internal module dependencies)
csv_io.py      -> models
algorithms.py  -> models
metrics.py     -> models
trace.py       -> models
gantt.py       -> models
gui.py         -> csv_io, algorithms, metrics, trace, gantt
main.py        -> gui
```

Do not create circular imports.

## 8. CSV fixtures

```text
input/sample.csv
tests/fixtures/tie.csv
tests/fixtures/idle.csv
tests/fixtures/leading_idle.csv
tests/fixtures/sjf_later_short.csv
tests/fixtures/invalid_duplicate.csv
tests/fixtures/invalid_idle_pid.csv
tests/fixtures/invalid_negative.csv
tests/fixtures/invalid_non_integer.csv
tests/fixtures/invalid_zero_burst.csv
tests/fixtures/invalid_empty.csv
tests/fixtures/invalid_no_rows.csv
tests/fixtures/invalid_header.csv
```

## 9. CSV output schemas

All output files include the algorithm name. `write_trace()` and `build_trace()` include every schedule segment, including `IDLE` segments. Optional summary values that are `None` are written as empty CSV cells.

```text
trace.csv:   algorithm,pid,start,end,duration
metrics.csv: algorithm,pid,arrival,burst,start,completion,waiting,turnaround,response
summary.csv: algorithm,avg_waiting,avg_turnaround,avg_response,cpu_utilization,throughput,context_switches
```

## 10. Hand-calculated oracle for `input/sample.csv`

```csv
pid,arrival,burst
P1,0,10
P2,1,2
P3,2,1
```

### FCFS

| Process | Start | Completion | Waiting | Turnaround | Response |
|---|---:|---:|---:|---:|---:|
| P1 | 0 | 10 | 0 | 10 | 0 |
| P2 | 10 | 12 | 9 | 11 | 9 |
| P3 | 12 | 13 | 10 | 11 | 10 |

Average waiting: `6.33`; average turnaround: `10.67`; average response: `6.33`.

### Non-preemptive SJF

| Process | Start | Completion | Waiting | Turnaround | Response |
|---|---:|---:|---:|---:|---:|
| P1 | 0 | 10 | 0 | 10 | 0 |
| P3 | 10 | 11 | 8 | 9 | 8 |
| P2 | 11 | 13 | 10 | 12 | 10 |

Average waiting: `6.00`; average turnaround: `10.33`; average response: `6.00`.

The SJF table above is shown in execution order. `compute_metrics()` returns rows in input order: `P1`, `P2`, `P3`.
