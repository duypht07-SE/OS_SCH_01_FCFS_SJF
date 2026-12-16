# OS_SCH_01_FCFS_SJF

Desktop application for simulating **First-Come, First-Served (FCFS)** and **non-preemptive Shortest Job First (SJF)** CPU scheduling.

## Team

| Member | Role |
|---|---|
| Duy | M1: Data, CSV, integration, project coordination |
| Phúc | M2: FCFS and SJF algorithms |
| Kiếm | M3: Metrics and trace |
| Tâm | M4: Tkinter GUI and Gantt chart |

## Environment

- Windows 10 or Windows 11
- Python 3.10 or later
- Tkinter (included with the standard Windows Python installer)

The repository currently contains the project scaffold. The application is not runnable until the module stubs are implemented.

## Input CSV

The required header is `pid,arrival,burst`. Each data row contains a unique process ID, a non-negative integer arrival time, and a positive integer CPU burst. See `input/sample.csv` for an example.

## Project layout

- `src/`: application modules
- `input/`: sample input files
- `output/`: generated output files
- `tests/fixtures/`: CSV fixtures for planned test cases
- `docs/interfaces.md`: shared data types, policies, and function interfaces
- `report/`: checkpoint and project reports

## Run

The app entry point will be `python main.py` once `src/gui.py` is implemented.

## Tests

The team plans to use Python's built-in `unittest` package:

```powershell
python -m unittest discover -s tests -v
```
