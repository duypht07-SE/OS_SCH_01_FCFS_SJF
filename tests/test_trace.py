
import csv
import tempfile
import unittest
from pathlib import Path

from src.models import Segment, ScheduleResult
from src.trace import build_trace, write_trace


class TestTrace(unittest.TestCase):

    def setUp(self):
        self.result = ScheduleResult(
            algorithm="FCFS",
            segments=[
                Segment("P1", 0, 3),
                Segment("IDLE", 3, 5),
                Segment("P2", 5, 8),
            ],
            start_time=0,
            end_time=8,
        )

    def test_build_trace_includes_idle(self):
        rows = build_trace(self.result)

        self.assertEqual(
            [row.pid for row in rows],
            ["P1", "IDLE", "P2"],
        )

    def test_build_trace_values(self):
        rows = build_trace(self.result)

        self.assertEqual(
            [(row.start, row.end, row.duration) for row in rows],
            [(0, 3, 3), (3, 5, 2), (5, 8, 3)],
        )

    def test_build_trace_algorithm(self):
        rows = build_trace(self.result)

        self.assertTrue(
            all(row.algorithm == "FCFS" for row in rows)
        )

    def test_empty_segments_raises_error(self):
        result = ScheduleResult(
            "FCFS",
            [],
            0,
            0,
        )

        with self.assertRaises(ValueError):
            build_trace(result)

    def test_write_trace_csv(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            path = Path(temp_dir) / "trace.csv"

            write_trace(path, self.result)

            with path.open(
                "r", newline="", encoding="utf-8-sig"
            ) as file:
                rows = list(csv.reader(file))

            self.assertEqual(
                rows[0],
                ["algorithm", "pid", "start", "end", "duration"],
            )

            self.assertEqual(len(rows), 4)
            self.assertEqual(rows[2][1], "IDLE")
            self.assertEqual(rows[2], ["FCFS", "IDLE", "3", "5", "2"])


if __name__ == "__main__":
    unittest.main()
