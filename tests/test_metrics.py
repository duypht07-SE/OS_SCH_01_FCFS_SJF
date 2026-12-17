
import unittest

from src.models import Process, Segment, ScheduleResult
from src.metrics import compute_metrics, summarize


class TestMetrics(unittest.TestCase):

    def setUp(self):
        self.processes = [
            Process("P1", 0, 10, 0),
            Process("P2", 1, 2, 1),
            Process("P3", 2, 1, 2),
        ]

        self.result = ScheduleResult(
            algorithm="SJF",
            segments=[
                Segment("P1", 0, 10),
                Segment("P3", 10, 11),
                Segment("P2", 11, 13),
            ],
            start_time=0,
            end_time=13,
        )

    def test_compute_metrics_preserves_input_order(self):
        metrics = compute_metrics(self.processes, self.result)
        self.assertEqual([m.pid for m in metrics], ["P1", "P2", "P3"])

    def test_compute_metrics_values(self):
        metrics = compute_metrics(self.processes, self.result)
        p1, p2, p3 = metrics

        self.assertEqual(
            (p1.start, p1.completion, p1.waiting, p1.turnaround, p1.response),
            (0, 10, 0, 10, 0),
        )
        self.assertEqual(
            (p2.start, p2.completion, p2.waiting, p2.turnaround, p2.response),
            (11, 13, 10, 12, 10),
        )
        self.assertEqual(
            (p3.start, p3.completion, p3.waiting, p3.turnaround, p3.response),
            (10, 11, 8, 9, 8),
        )

    def test_missing_schedule_segment_raises_error(self):
        result = ScheduleResult("FCFS", [Segment("P1", 0, 10)], 0, 10)
        with self.assertRaises(ValueError):
            compute_metrics(self.processes, result)

    def test_empty_processes_raises_error(self):
        with self.assertRaises(ValueError):
            compute_metrics([], self.result)

    def test_summarize(self):
        metrics = compute_metrics(self.processes, self.result)
        summary = summarize(metrics, self.result)

        self.assertEqual(summary.avg_waiting, 6.00)
        self.assertEqual(summary.avg_turnaround, 10.33)
        self.assertEqual(summary.avg_response, 6.00)

        self.assertIsNone(summary.cpu_utilization)
        self.assertIsNone(summary.throughput)
        self.assertIsNone(summary.context_switches)

    def test_empty_metrics_raises_error(self):
        with self.assertRaises(ValueError):
            summarize([], self.result)

    def test_compute_metrics_with_idle_segment(self):
        processes = [
            Process("P1", 0, 5, 0),
            Process("P2", 10, 2, 1),
        ]

        result = ScheduleResult(
            algorithm="FCFS",
            segments=[
                Segment("P1", 0, 5),
                Segment("IDLE", 5, 10),
                Segment("P2", 10, 12),
            ],
            start_time=0,
            end_time=12,
        )

        metrics = compute_metrics(processes, result)

        self.assertEqual([m.pid for m in metrics], ["P1", "P2"])

        self.assertEqual(
            [(m.start, m.completion, m.waiting,
              m.turnaround, m.response) for m in metrics],
            [
                (0, 5, 0, 5, 0),
                (10, 12, 0, 2, 0),
            ],
        )


if __name__ == "__main__":
    unittest.main()
