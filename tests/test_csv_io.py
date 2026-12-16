"""Tests for M1 CSV input and output handling."""

import csv
import tempfile
import unittest
from pathlib import Path

from src.csv_io import read_processes, write_metrics, write_summary
from src.models import Process, ProcessMetrics, ScheduleResult, Segment, Summary


FIXTURES = Path(__file__).resolve().parent / "fixtures"


class ReadProcessesTests(unittest.TestCase):
    def test_reads_sample_and_assigns_order(self) -> None:
        processes = read_processes(FIXTURES.parents[1] / "input" / "sample.csv")

        self.assertEqual(
            processes,
            [
                Process(pid="P1", arrival=0, burst=10, order=0),
                Process(pid="P2", arrival=1, burst=2, order=1),
                Process(pid="P3", arrival=2, burst=1, order=2),
            ],
        )

    def test_skips_blank_rows_and_keeps_contiguous_order(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            csv_path = Path(temp_dir) / "blank_rows.csv"
            csv_path.write_text(
                "pid,arrival,burst\nP1,0,2\n\n   \nP2,3,1\n",
                encoding="utf-8",
            )

            processes = read_processes(csv_path)

        self.assertEqual([process.order for process in processes], [0, 1])
        self.assertEqual([process.pid for process in processes], ["P1", "P2"])

    def test_rejects_malformed_rows(self) -> None:
        cases = {
            "single column": "pid,arrival,burst\nP1\n",
            "missing column": "pid,arrival,burst\nP1,0\n",
            "extra column": "pid,arrival,burst\nP1,0,2,extra\n",
            "empty pid": "pid,arrival,burst\n,0,2\n",
            "whitespace pid": "pid,arrival,burst\n   ,0,2\n",
            "invalid burst": "pid,arrival,burst\nP1,0,two\n",
        }

        with tempfile.TemporaryDirectory() as temp_dir:
            for name, content in cases.items():
                with self.subTest(case=name):
                    csv_path = Path(temp_dir) / f"{name.replace(' ', '_')}.csv"
                    csv_path.write_text(content, encoding="utf-8")

                    with self.assertRaises(ValueError):
                        read_processes(csv_path)

    def test_rejects_invalid_fixtures(self) -> None:
        invalid_names = [
            "invalid_duplicate.csv",
            "invalid_empty.csv",
            "invalid_header.csv",
            "invalid_idle_pid.csv",
            "invalid_negative.csv",
            "invalid_no_rows.csv",
            "invalid_non_integer.csv",
            "invalid_zero_burst.csv",
        ]

        for name in invalid_names:
            with self.subTest(fixture=name):
                with self.assertRaises(ValueError):
                    read_processes(FIXTURES / name)


class CsvWriterTests(unittest.TestCase):
    def test_writes_metrics_with_expected_schema(self) -> None:
        result = ScheduleResult(
            algorithm="FCFS",
            segments=[Segment(pid="P1", start=0, end=2)],
            start_time=0,
            end_time=2,
        )
        metrics = [
            ProcessMetrics(
                pid="P1",
                arrival=0,
                burst=2,
                start=0,
                completion=2,
                waiting=0,
                turnaround=2,
                response=0,
            )
        ]

        with tempfile.TemporaryDirectory() as temp_dir:
            output_path = Path(temp_dir) / "metrics.csv"
            write_metrics(output_path, result, metrics)
            with output_path.open(newline="", encoding="utf-8") as stream:
                rows = list(csv.reader(stream))

        self.assertEqual(
            rows[0],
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
            ],
        )
        self.assertEqual(rows[1], ["FCFS", "P1", "0", "2", "0", "2", "0", "2", "0"])

    def test_writes_blank_cells_for_optional_summary_values(self) -> None:
        result = ScheduleResult(
            algorithm="SJF",
            segments=[Segment(pid="P1", start=0, end=2)],
            start_time=0,
            end_time=2,
        )
        summary = Summary(
            avg_waiting=0.0,
            avg_turnaround=2.0,
            avg_response=0.0,
        )

        with tempfile.TemporaryDirectory() as temp_dir:
            output_path = Path(temp_dir) / "summary.csv"
            write_summary(output_path, result, summary)
            with output_path.open(newline="", encoding="utf-8") as stream:
                rows = list(csv.reader(stream))

        self.assertEqual(
            rows[0],
            [
                "algorithm",
                "avg_waiting",
                "avg_turnaround",
                "avg_response",
                "cpu_utilization",
                "throughput",
                "context_switches",
            ],
        )
        self.assertEqual(rows[1], ["SJF", "0.00", "2.00", "0.00", "", "", ""])


if __name__ == "__main__":
    unittest.main()
