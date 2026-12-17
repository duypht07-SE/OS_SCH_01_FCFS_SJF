
import unittest

from src.gantt import compute_gantt_layout
from src.models import Segment


class TestGanttLayout(unittest.TestCase):

    def test_single_segment(self):
        segments = [
            Segment(pid="P1", start=0, end=5)
        ]

        result = compute_gantt_layout(segments, 500)

        self.assertEqual(len(result), 1)
        self.assertEqual(result[0].x, 0)
        self.assertEqual(result[0].width, 500)

    def test_multiple_segments(self):
        segments = [
            Segment(pid="P1", start=0, end=5),
            Segment(pid="P2", start=5, end=10),
        ]

        result = compute_gantt_layout(segments, 500)

        self.assertEqual(result[0].x, 0)
        self.assertEqual(result[0].width, 250)

        self.assertEqual(result[1].x, 250)
        self.assertEqual(result[1].width, 250)

    def test_idle_segment(self):
        segments = [
            Segment(pid="P1", start=0, end=2),
            Segment(pid="IDLE", start=2, end=4),
            Segment(pid="P2", start=4, end=7),
        ]

        result = compute_gantt_layout(segments, 700)

        self.assertEqual(result[1].segment.pid, "IDLE")
        self.assertEqual(result[1].x, 200)
        self.assertEqual(result[1].width, 200)

    def test_invalid_width(self):
        segments = [
            Segment(pid="P1", start=0, end=5)
        ]

        with self.assertRaises(ValueError):
            compute_gantt_layout(segments, 0)

    def test_negative_width(self):
        segments = [
            Segment(pid="P1", start=0, end=5)
        ]

        with self.assertRaises(ValueError):
            compute_gantt_layout(segments, -100)

    def test_empty_segments(self):
        with self.assertRaises(ValueError):
            compute_gantt_layout([], 500)

    def test_invalid_end_time(self):
        segments = [
            Segment(pid="P1", start=0, end=0)
        ]

        with self.assertRaises(ValueError):
            compute_gantt_layout(segments, 500)


if __name__ == "__main__":
    unittest.main()
