"""Unit tests for FCFS and non-preemptive SJF."""

import unittest
from pathlib import Path

from src.csv_io import read_processes
from src.algorithms import fcfs, sjf_nonpreemptive


class TestAlgorithms(unittest.TestCase):

    # Set up test data directory
    def setUp(self):
        self.fixtures = Path(__file__).parent / "fixtures"

    def load_fixture(self, filename):
        return read_processes(self.fixtures / filename)

    def get_segments(self, result):
        return [
            (segment.pid, segment.start, segment.end)
            for segment in result.segments
        ]

    # 1. Test tie
    def test_fcfs_tie(self):
        processes = self.load_fixture("tie.csv")
        result = fcfs(processes)

        self.assertEqual(
            self.get_segments(result),
            [
                ("P1", 0, 5),
                ("P2", 5, 10),
                ("P3", 10, 15),
            ],
        )

    def test_sjf_tie(self):
        processes = self.load_fixture("tie.csv")
        result = sjf_nonpreemptive(processes)

        self.assertEqual(
            self.get_segments(result),
            [
                ("P1", 0, 5),
                ("P2", 5, 10),
                ("P3", 10, 15),
            ],
        )

    # 2. Test CPU idle time
    def test_fcfs_idle(self):
        processes = self.load_fixture("idle.csv")
        result = fcfs(processes)

        self.assertEqual(
            self.get_segments(result),
            [
                ("P1", 0, 5),
                ("IDLE", 5, 10),
                ("P2", 10, 12),
            ],
        )

    def test_sjf_idle(self):
        processes = self.load_fixture("idle.csv")
        result = sjf_nonpreemptive(processes)

        self.assertEqual(
            self.get_segments(result),
            [
                ("P1", 0, 5),
                ("IDLE", 5, 10),
                ("P2", 10, 12),
            ],
        )

    # 3. Test leading idle time
    def test_fcfs_leading_idle(self):
        processes = self.load_fixture("leading_idle.csv")
        result = fcfs(processes)

        self.assertEqual(
            self.get_segments(result),
            [
                ("IDLE", 0, 5),
                ("P1", 5, 7),
                ("IDLE", 7, 10),
                ("P2", 10, 13),
            ],
        )

    def test_sjf_leading_idle(self):
        processes = self.load_fixture("leading_idle.csv")
        result = sjf_nonpreemptive(processes)

        self.assertEqual(
            self.get_segments(result),
            [
                ("IDLE", 0, 5),
                ("P1", 5, 7),
                ("IDLE", 7, 10),
                ("P2", 10, 13),
            ],
        )

    # 4. Test SJF with a shorter process arriving later
    def test_fcfs_sjf_later_short(self):
        processes = self.load_fixture("sjf_later_short.csv")
        result = fcfs(processes)

        self.assertEqual(
            self.get_segments(result),
            [
                ("P1", 0, 8),
                ("P2", 8, 12),
                ("P3", 12, 13),
            ],
        )

    def test_sjf_later_short(self):
        processes = self.load_fixture("sjf_later_short.csv")
        result = sjf_nonpreemptive(processes)

        self.assertEqual(
            self.get_segments(result),
            [
                ("P1", 0, 8),
                ("P3", 8, 9),
                ("P2", 9, 13),
            ],
        )

    # 5. Test empty process list
    def test_empty_fcfs(self):
        with self.assertRaises(ValueError):
            fcfs([])

    def test_empty_sjf(self):
        with self.assertRaises(ValueError):
            sjf_nonpreemptive([])


if __name__ == "__main__":
    unittest.main()