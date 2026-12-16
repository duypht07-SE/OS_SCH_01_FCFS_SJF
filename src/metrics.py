"""Per-process and aggregate scheduling metrics. Implementation is pending."""

from src.models import Process, ProcessMetrics, ScheduleResult, Summary


def compute_metrics(
    processes: list[Process],
    result: ScheduleResult,
) -> list[ProcessMetrics]:
    """Compute waiting, turnaround, and response times."""
    if not processes:
        raise ValueError("At least one process is required.")
    raise NotImplementedError


def summarize(
    metrics: list[ProcessMetrics],
    result: ScheduleResult,
) -> Summary:
    """Compute average metrics and optional summary values."""
    if not metrics:
        raise ValueError("At least one process metric is required.")
    raise NotImplementedError
