"""Integration tests for the complete scheduling pipeline.

Pipeline under test:
    read_processes -> fcfs / sjf_nonpreemptive
    -> compute_metrics -> summarize -> build_trace
"""

import unittest
from pathlib import Path

from src.algorithms import fcfs, sjf_nonpreemptive
from src.csv_io import read_processes
from src.metrics import compute_metrics, summarize
from src.trace import build_trace


ROOT = Path(__file__).resolve().parent.parent
FIXTURES = ROOT / "tests" / "fixtures"


class IntegrationTests(unittest.TestCase):
    def load_sample(self):
        return read_processes(ROOT / "input" / "sample.csv")

    def load_fixture(self, filename):
        return read_processes(FIXTURES / filename)

    def assert_pipeline(
        self,
        processes,
        algorithm,
        expected_algorithm,
        expected_segments,
        expected_end_time,
        expected_metrics,
        expected_summary,
    ):
        """Run the whole pipeline and compare every stage with hand-computed values."""
        result = algorithm(processes)

        self.assertEqual(result.algorithm, expected_algorithm)
        self.assertEqual(result.start_time, 0)
        self.assertEqual(result.end_time, expected_end_time)
        self.assertEqual(
            [(segment.pid, segment.start, segment.end) for segment in result.segments],
            expected_segments,
        )

        metrics = compute_metrics(processes, result)
        self.assertEqual(
            [
                (
                    item.pid,
                    item.start,
                    item.completion,
                    item.waiting,
                    item.turnaround,
                    item.response,
                )
                for item in metrics
            ],
            expected_metrics,
        )

        summary = summarize(metrics, result)
        avg_waiting, avg_turnaround, avg_response = expected_summary
        self.assertAlmostEqual(summary.avg_waiting, avg_waiting, places=2)
        self.assertAlmostEqual(summary.avg_turnaround, avg_turnaround, places=2)
        self.assertAlmostEqual(summary.avg_response, avg_response, places=2)
        self.assertIsNone(summary.cpu_utilization)
        self.assertIsNone(summary.throughput)
        self.assertIsNone(summary.context_switches)

        trace_rows = build_trace(result)
        self.assertEqual(
            [
                (
                    row.algorithm,
                    row.pid,
                    row.start,
                    row.end,
                    row.duration,
                )
                for row in trace_rows
            ],
            [
                (
                    expected_algorithm,
                    pid,
                    start,
                    end,
                    end - start,
                )
                for pid, start, end in expected_segments
            ],
        )

    def test_sample_fcfs_pipeline(self):
        self.assert_pipeline(
            self.load_sample(),
            fcfs,
            "FCFS",
            [
                ("P1", 0, 10),
                ("P2", 10, 12),
                ("P3", 12, 13),
            ],
            13,
            [
                ("P1", 0, 10, 0, 10, 0),
                ("P2", 10, 12, 9, 11, 9),
                ("P3", 12, 13, 10, 11, 10),
            ],
            (6.33, 10.67, 6.33),
        )

    def test_sample_sjf_pipeline(self):
        self.assert_pipeline(
            self.load_sample(),
            sjf_nonpreemptive,
            "SJF",
            [
                ("P1", 0, 10),
                ("P3", 10, 11),
                ("P2", 11, 13),
            ],
            13,
            [
                ("P1", 0, 10, 0, 10, 0),
                ("P2", 11, 13, 10, 12, 10),
                ("P3", 10, 11, 8, 9, 8),
            ],
            (6.00, 10.33, 6.00),
        )

    def test_tie_fixture_for_both_algorithms(self):
        expected_segments = [
            ("P1", 0, 5),
            ("P2", 5, 10),
            ("P3", 10, 15),
        ]
        expected_metrics = [
            ("P1", 0, 5, 0, 5, 0),
            ("P2", 5, 10, 5, 10, 5),
            ("P3", 10, 15, 10, 15, 10),
        ]

        for algorithm, name in [
            (fcfs, "FCFS"),
            (sjf_nonpreemptive, "SJF"),
        ]:
            with self.subTest(algorithm=name):
                self.assert_pipeline(
                    self.load_fixture("tie.csv"),
                    algorithm,
                    name,
                    expected_segments,
                    15,
                    expected_metrics,
                    (5.00, 10.00, 5.00),
                )

    def test_idle_fixture_for_both_algorithms(self):
        expected_segments = [
            ("P1", 0, 5),
            ("IDLE", 5, 10),
            ("P2", 10, 12),
        ]
        expected_metrics = [
            ("P1", 0, 5, 0, 5, 0),
            ("P2", 10, 12, 0, 2, 0),
        ]

        for algorithm, name in [
            (fcfs, "FCFS"),
            (sjf_nonpreemptive, "SJF"),
        ]:
            with self.subTest(algorithm=name):
                self.assert_pipeline(
                    self.load_fixture("idle.csv"),
                    algorithm,
                    name,
                    expected_segments,
                    12,
                    expected_metrics,
                    (0.00, 3.50, 0.00),
                )

    def test_leading_idle_fixture_for_both_algorithms(self):
        expected_segments = [
            ("IDLE", 0, 5),
            ("P1", 5, 7),
            ("IDLE", 7, 10),
            ("P2", 10, 13),
        ]
        expected_metrics = [
            ("P1", 5, 7, 0, 2, 0),
            ("P2", 10, 13, 0, 3, 0),
        ]

        for algorithm, name in [
            (fcfs, "FCFS"),
            (sjf_nonpreemptive, "SJF"),
        ]:
            with self.subTest(algorithm=name):
                self.assert_pipeline(
                    self.load_fixture("leading_idle.csv"),
                    algorithm,
                    name,
                    expected_segments,
                    13,
                    expected_metrics,
                    (0.00, 2.50, 0.00),
                )

    def test_sjf_later_short_fcfs_pipeline(self):
        self.assert_pipeline(
            self.load_fixture("sjf_later_short.csv"),
            fcfs,
            "FCFS",
            [
                ("P1", 0, 8),
                ("P2", 8, 12),
                ("P3", 12, 13),
            ],
            13,
            [
                ("P1", 0, 8, 0, 8, 0),
                ("P2", 8, 12, 7, 11, 7),
                ("P3", 12, 13, 10, 11, 10),
            ],
            (5.67, 10.00, 5.67),
        )

    def test_sjf_later_short_sjf_pipeline(self):
        self.assert_pipeline(
            self.load_fixture("sjf_later_short.csv"),
            sjf_nonpreemptive,
            "SJF",
            [
                ("P1", 0, 8),
                ("P3", 8, 9),
                ("P2", 9, 13),
            ],
            13,
            [
                ("P1", 0, 8, 0, 8, 0),
                ("P2", 9, 13, 8, 12, 8),
                ("P3", 8, 9, 6, 7, 6),
            ],
            (4.67, 9.00, 4.67),
        )


if __name__ == "__main__":
    unittest.main()
