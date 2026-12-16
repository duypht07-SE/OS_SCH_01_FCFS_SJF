
"""Per-process and aggregate scheduling metrics."""

from src.models import Process, ProcessMetrics, ScheduleResult, Summary


def compute_metrics(
    processes: list[Process],
    result: ScheduleResult,
) -> list[ProcessMetrics]:
    """Compute waiting, turnaround, and response times.

    Return metrics in ascending input order, regardless of execution order.
    """
    if not processes:
        raise ValueError("At least one process is required.")

    # Map each scheduled process to its CPU segment.
    segments_by_pid = {}

    for segment in result.segments:
        if segment.pid == "IDLE":
            continue

        if segment.pid in segments_by_pid:
            raise ValueError(
                f"Duplicate schedule segment for process '{segment.pid}'."
            )

        segments_by_pid[segment.pid] = segment

    metrics = []

    for process in sorted(processes, key=lambda p: p.order):
        segment = segments_by_pid.get(process.pid)

        if segment is None:
            raise ValueError(
                f"No matching schedule segment for process '{process.pid}'."
            )

        start = segment.start
        completion = segment.end

        turnaround = completion - process.arrival
        waiting = turnaround - process.burst
        response = start - process.arrival

        metrics.append(
            ProcessMetrics(
                pid=process.pid,
                arrival=process.arrival,
                burst=process.burst,
                start=start,
                completion=completion,
                waiting=waiting,
                turnaround=turnaround,
                response=response,
            )
        )

    return metrics


def summarize(
    metrics: list[ProcessMetrics],
    result: ScheduleResult,
) -> Summary:
    """Compute average metrics.

    Optional summary values remain None at Checkpoint 01.
    """
    if not metrics:
        raise ValueError("At least one process metric is required.")

    count = len(metrics)

    avg_waiting = round(
        sum(item.waiting for item in metrics) / count, 2
    )
    avg_turnaround = round(
        sum(item.turnaround for item in metrics) / count, 2
    )
    avg_response = round(
        sum(item.response for item in metrics) / count, 2
    )

    return Summary(
        avg_waiting=avg_waiting,
        avg_turnaround=avg_turnaround,
        avg_response=avg_response,
        cpu_utilization=None,
        throughput=None,
        context_switches=None,
    )
