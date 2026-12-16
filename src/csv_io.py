"""CSV input validation and output writers."""

import csv
from pathlib import Path

from src.models import Process, ProcessMetrics, ScheduleResult, Summary


EXPECTED_HEADER = ["pid", "arrival", "burst"]


def _is_blank_row(row: list[str]) -> bool:
    """Return True for an empty physical row, not a row of empty CSV cells."""
    return not row or (len(row) == 1 and not row[0].strip())


def read_processes(path: str | Path) -> list[Process]:
    """Read and validate processes from a CSV file."""
    processes: list[Process] = []
    seen_pids: set[str] = set()

    try:
        with Path(path).open("r", newline="", encoding="utf-8-sig") as stream:
            reader = csv.reader(stream)
            header: list[str] | None = None

            for row in reader:
                if _is_blank_row(row):
                    continue
                header = row
                break

            if header is None:
                raise ValueError("CSV file is empty or has no header.")
            if header != EXPECTED_HEADER:
                raise ValueError(
                    "CSV header must be exactly: pid,arrival,burst."
                )

            for row in reader:
                if _is_blank_row(row):
                    continue

                line_number = reader.line_num
                if len(row) != len(EXPECTED_HEADER):
                    raise ValueError(
                        f"Line {line_number}: expected 3 columns "
                        "(pid,arrival,burst)."
                    )

                pid = row[0].strip()
                if not pid:
                    raise ValueError(f"Line {line_number}: PID must not be empty.")
                if pid.casefold() == "idle":
                    raise ValueError(
                        f"Line {line_number}: PID 'IDLE' is reserved for CPU idle time."
                    )

                pid_key = pid.casefold()
                if pid_key in seen_pids:
                    raise ValueError(
                        f"Line {line_number}: duplicate PID '{pid}' "
                        "(comparison is case-insensitive)."
                    )

                try:
                    arrival = int(row[1].strip())
                except ValueError as exc:
                    raise ValueError(
                        f"Line {line_number}: arrival must be an integer."
                    ) from exc
                if arrival < 0:
                    raise ValueError(
                        f"Line {line_number}: arrival must be greater than or equal to 0."
                    )

                try:
                    burst = int(row[2].strip())
                except ValueError as exc:
                    raise ValueError(
                        f"Line {line_number}: burst must be an integer."
                    ) from exc
                if burst <= 0:
                    raise ValueError(
                        f"Line {line_number}: burst must be greater than 0."
                    )

                seen_pids.add(pid_key)
                processes.append(
                    Process(pid=pid, arrival=arrival, burst=burst, order=len(processes))
                )

    except csv.Error as exc:
        raise ValueError(f"Invalid CSV data: {exc}") from exc

    if not processes:
        raise ValueError("CSV must contain at least one process row.")

    return processes


def write_metrics(
    path: str | Path,
    result: ScheduleResult,
    metrics: list[ProcessMetrics],
) -> None:
    """Write per-process metrics to CSV."""
    with Path(path).open("w", newline="", encoding="utf-8") as stream:
        writer = csv.writer(stream)
        writer.writerow(
            [
                "algorithm",
                "pid",
                "arrival",
                "burst",
                "start",
                "completion",
                "waiting",
                "turnaround",
                "response",
            ]
        )
        for row in metrics:
            writer.writerow(
                [
                    result.algorithm,
                    row.pid,
                    row.arrival,
                    row.burst,
                    row.start,
                    row.completion,
                    row.waiting,
                    row.turnaround,
                    row.response,
                ]
            )


def write_summary(
    path: str | Path,
    result: ScheduleResult,
    summary: Summary,
) -> None:
    """Write aggregate metrics to CSV."""
    with Path(path).open("w", newline="", encoding="utf-8") as stream:
        writer = csv.writer(stream)
        writer.writerow(
            [
                "algorithm",
                "avg_waiting",
                "avg_turnaround",
                "avg_response",
                "cpu_utilization",
                "throughput",
                "context_switches",
            ]
        )
        writer.writerow(
            [
                result.algorithm,
                f"{summary.avg_waiting:.2f}",
                f"{summary.avg_turnaround:.2f}",
                f"{summary.avg_response:.2f}",
                summary.cpu_utilization,
                summary.throughput,
                summary.context_switches,
            ]
        )
