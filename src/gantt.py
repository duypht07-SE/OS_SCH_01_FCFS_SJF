
"""Gantt chart layout calculations."""
from dataclasses import dataclass
from src.models import Segment
@dataclass(frozen=True)
class GanttBlock:
    segment: Segment
    x: float
    width: float
def compute_gantt_layout(
    segments: list[Segment],
    total_width: float,
) -> list[GanttBlock]:
    """Map schedule segments to horizontal positions and widths."""

    if total_width <= 0:
        raise ValueError("total_width must be greater than zero.")

    if not segments:
        raise ValueError("At least one schedule segment is required.")

    if segments[-1].end <= 0:
        raise ValueError("Schedule end time must be greater than zero.")

    scale = total_width / segments[-1].end

    blocks = []

    for segment in segments:
        x = segment.start * scale
        width = (segment.end - segment.start) * scale

        block = GanttBlock(
            segment=segment,
            x=x,
            width=width,
        )

        blocks.append(block)
    return blocks
