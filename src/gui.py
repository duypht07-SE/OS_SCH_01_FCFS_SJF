
"""Tkinter user interface for CPU scheduling simulation."""

import tkinter as tk
from tkinter import ttk, filedialog, messagebox

from src import algorithms, csv_io, metrics, gantt, trace


class SchedulingApp:

    def __init__(self, root):
        self.root = root
        self.root.title("CPU Scheduling Simulator - FCFS & SJF")
        self.root.geometry("1050x820")
        self.root.minsize(850, 560)

        self.processes = []
        self.result = None
        self.process_metrics = []
        self.summary = None

        self.algorithm_var = tk.StringVar(value="FCFS")
        self.file_var = tk.StringVar(value="No CSV file selected")

        self.create_widgets()

    def create_widgets(self):
        # Scrollable container: keeps every control reachable on small windows
        # and on high-DPI screens where the usable height is reduced.
        outer = ttk.Frame(self.root)
        outer.pack(fill="both", expand=True)

        self.canvas = tk.Canvas(outer, highlightthickness=0)
        scrollbar = ttk.Scrollbar(
            outer,
            orient="vertical",
            command=self.canvas.yview
        )
        self.canvas.configure(yscrollcommand=scrollbar.set)

        scrollbar.pack(side="right", fill="y")
        self.canvas.pack(side="left", fill="both", expand=True)

        self.content = ttk.Frame(self.canvas)
        self._content_window = self.canvas.create_window(
            (0, 0),
            window=self.content,
            anchor="nw"
        )
        self._content_width = 0

        self.content.bind("<Configure>", self._on_content_configure)
        self.canvas.bind("<Configure>", self._on_canvas_configure)
        self.root.bind_all("<MouseWheel>", self._on_mousewheel)

        # Title
        title = ttk.Label(
            self.content,
            text="CPU SCHEDULING SIMULATOR",
            font=("Arial", 20, "bold")
        )
        title.pack(pady=10)

        # Input section
        input_frame = ttk.LabelFrame(
            self.content,
            text="Input Data",
            padding=10
        )
        input_frame.pack(fill="x", padx=15, pady=5)

        ttk.Button(
            input_frame,
            text="Load CSV",
            command=self.load_csv
        ).pack(side="left", padx=5)

        ttk.Label(
            input_frame,
            textvariable=self.file_var
        ).pack(side="left", padx=10)

        # Algorithm selection
        algorithm_frame = ttk.Frame(self.content)
        algorithm_frame.pack(fill="x", padx=15, pady=8)

        ttk.Label(
            algorithm_frame,
            text="Select Algorithm:"
        ).pack(side="left", padx=5)

        algorithm_box = ttk.Combobox(
            algorithm_frame,
            textvariable=self.algorithm_var,
            values=["FCFS", "SJF"],
            state="readonly",
            width=15
        )
        algorithm_box.pack(side="left", padx=5)

        ttk.Button(
            algorithm_frame,
            text="Run Simulation",
            command=self.run_simulation
        ).pack(side="left", padx=15)

        # Process information
        process_frame = ttk.LabelFrame(
            self.content,
            text="Processes",
            padding=10
        )
        process_frame.pack(fill="x", padx=15, pady=5)

        self.process_table = ttk.Treeview(
            process_frame,
            columns=("pid", "arrival", "burst"),
            show="headings",
            height=4
        )

        for column, heading in [
            ("pid", "Process ID"),
            ("arrival", "Arrival Time"),
            ("burst", "Burst Time")
        ]:
            self.process_table.heading(column, text=heading)
            self.process_table.column(column, anchor="center", width=150)

        self.process_table.pack(fill="x")

        # Gantt chart
        gantt_frame = ttk.LabelFrame(
            self.content,
            text="Gantt Chart",
            padding=10
        )
        gantt_frame.pack(fill="x", padx=15, pady=10)

        self.gantt_canvas = tk.Canvas(
            gantt_frame,
            height=130,
            background="white"
        )
        self.gantt_canvas.pack(fill="x")

        # Metrics table
        metrics_frame = ttk.LabelFrame(
            self.content,
            text="Process Metrics",
            padding=10
        )
        metrics_frame.pack(fill="both", expand=True, padx=15, pady=5)

        columns = (
            "pid", "arrival", "burst", "start",
            "completion", "waiting", "turnaround", "response"
        )

        self.metrics_table = ttk.Treeview(
            metrics_frame,
            columns=columns,
            show="headings",
            height=5
        )

        headings = {
            "pid": "PID",
            "arrival": "Arrival",
            "burst": "Burst",
            "start": "Start",
            "completion": "Completion",
            "waiting": "Waiting",
            "turnaround": "Turnaround",
            "response": "Response"
        }

        for column in columns:
            self.metrics_table.heading(
                column,
                text=headings[column]
            )
            self.metrics_table.column(
                column,
                anchor="center",
                width=105
            )

        self.metrics_table.pack(fill="both", expand=True)

        # Summary
        self.summary_label = ttk.Label(
            self.content,
            text="Waiting: - | Turnaround: - | Response: -",
            font=("Arial", 11, "bold")
        )
        self.summary_label.pack(pady=8)

        # Export buttons
        export_frame = ttk.Frame(self.content)
        export_frame.pack(pady=8)

        ttk.Button(
            export_frame,
            text="Export Metrics",
            command=self.export_metrics
        ).pack(side="left", padx=5)

        ttk.Button(
            export_frame,
            text="Export Summary",
            command=self.export_summary
        ).pack(side="left", padx=5)

        ttk.Button(
            export_frame,
            text="Export Trace",
            command=self.export_trace
        ).pack(side="left", padx=5)

    def _on_content_configure(self, event=None):
        """Refresh the scrollregion whenever the content changes size."""
        self._update_scrollregion()

    def _on_canvas_configure(self, event):
        """Keep the scrollable content exactly as wide as the canvas."""
        if event.width > 0 and event.width != self._content_width:
            self._content_width = event.width
            self.canvas.itemconfigure(self._content_window, width=event.width)
            self._update_scrollregion()

    def _update_scrollregion(self):
        bbox = self.canvas.bbox("all")
        if bbox is not None:
            self.canvas.configure(scrollregion=bbox)

    def _on_mousewheel(self, event):
        """Scroll the page with the mouse wheel, leaving tables/comboboxes alone."""
        if isinstance(event.widget, (ttk.Treeview, ttk.Combobox)):
            return
        self.canvas.yview_scroll(int(-event.delta / 120), "units")

    def load_csv(self):
        path = filedialog.askopenfilename(
            title="Select process CSV file",
            filetypes=[("CSV files", "*.csv")]
        )

        if not path:
            return

        try:
            self.processes = csv_io.read_processes(path)

            self.file_var.set(path)

            self.process_table.delete(
                *self.process_table.get_children()
            )

            for process in self.processes:
                self.process_table.insert(
                    "",
                    "end",
                    values=(
                        process.pid,
                        process.arrival,
                        process.burst
                    )
                )

            self.clear_results()

        except ValueError as error:
            messagebox.showerror("Invalid CSV", str(error))

        except OSError as error:
            messagebox.showerror("File Error", str(error))

    def clear_results(self):
        self.result = None
        self.process_metrics = []
        self.summary = None

        self.metrics_table.delete(
            *self.metrics_table.get_children()
        )

        self.gantt_canvas.delete("all")

        self.summary_label.config(
            text="Waiting: - | Turnaround: - | Response: -"
        )

    def run_simulation(self):
        try:
            if not self.processes:
                raise ValueError("Please load a CSV file first.")

            selected = self.algorithm_var.get()

            # Run scheduling algorithm
            if selected == "FCFS":
                self.result = algorithms.fcfs(self.processes)

            elif selected == "SJF":
                self.result = algorithms.sjf_nonpreemptive(
                    self.processes
                )

            else:
                raise ValueError("Invalid scheduling algorithm.")

            # Calculate metrics
            self.process_metrics = metrics.compute_metrics(
                self.processes,
                self.result
            )

            self.summary = metrics.summarize(
                self.process_metrics,
                self.result
            )

            # Display results
            self.display_metrics()
            self.display_summary()
            self.display_gantt()

        except ValueError as error:
            messagebox.showerror("Simulation Error", str(error))

    def display_metrics(self):
        self.metrics_table.delete(
            *self.metrics_table.get_children()
        )

        for item in self.process_metrics:
            self.metrics_table.insert(
                "",
                "end",
                values=(
                    item.pid,
                    item.arrival,
                    item.burst,
                    item.start,
                    item.completion,
                    item.waiting,
                    item.turnaround,
                    item.response
                )
            )

    def display_summary(self):
        self.summary_label.config(
            text=(
                f"Average Waiting: {self.summary.avg_waiting:.2f}   |   "
                f"Average Turnaround: {self.summary.avg_turnaround:.2f}   |   "
                f"Average Response: {self.summary.avg_response:.2f}"
            )
        )

    def display_gantt(self):
        self.gantt_canvas.delete("all")
        self.root.update_idletasks()

        canvas_width = max(
            300,
            self.gantt_canvas.winfo_width() - 40
        )

        blocks = gantt.compute_gantt_layout(
            self.result.segments,
            canvas_width
        )

        offset = 20
        top = 30
        bottom = 85

        colors = [
            "#4A90D9",
            "#36A477",
            "#E5A443",
            "#9270C9",
            "#D66B73",
            "#46A6AD"
        ]

        process_colors = {}

        for block in blocks:
            segment = block.segment

            x1 = offset + block.x
            x2 = x1 + block.width

            if segment.pid == "IDLE":
                color = "#999999"
            else:
                if segment.pid not in process_colors:
                    process_colors[segment.pid] = colors[
                        len(process_colors) % len(colors)
                    ]
                color = process_colors[segment.pid]

            self.gantt_canvas.create_rectangle(
                x1, top, x2, bottom,
                fill=color,
                outline="white",
                width=2
            )

            if block.width >= 25:
                self.gantt_canvas.create_text(
                    (x1 + x2) / 2,
                    (top + bottom) / 2,
                    text=segment.pid,
                    fill="white",
                    font=("Arial", 10, "bold")
                )

            self.gantt_canvas.create_text(
                x1, bottom + 15,
                text=str(segment.start),
                anchor="n"
            )

        # Final time marker
        self.gantt_canvas.create_text(
            offset + canvas_width,
            bottom + 15,
            text=str(self.result.end_time),
            anchor="n"
        )

        self.gantt_canvas.configure(
            scrollregion=(
                0, 0,
                offset + canvas_width + 20,
                120
            )
        )

    def export_metrics(self):
        if self.result is None:
            messagebox.showwarning(
                "Warning", "Run simulation first."
            )
            return

        path = filedialog.asksaveasfilename(
            defaultextension=".csv",
            filetypes=[("CSV files", "*.csv")]
        )

        if path:
            try:
                csv_io.write_metrics(
                    path,
                    self.result,
                    self.process_metrics
                )
                messagebox.showinfo(
                    "Success", "Metrics exported successfully."
                )
            except (ValueError, OSError) as error:
                messagebox.showerror("Export Error", str(error))

    def export_summary(self):
        if self.result is None:
            messagebox.showwarning(
                "Warning", "Run simulation first."
            )
            return

        path = filedialog.asksaveasfilename(
            defaultextension=".csv",
            filetypes=[("CSV files", "*.csv")]
        )

        if path:
            try:
                csv_io.write_summary(
                    path,
                    self.result,
                    self.summary
                )
                messagebox.showinfo(
                    "Success", "Summary exported successfully."
                )
            except (ValueError, OSError) as error:
                messagebox.showerror("Export Error", str(error))

    def export_trace(self):
        if self.result is None:
            messagebox.showwarning(
                "Warning", "Run simulation first."
            )
            return

        path = filedialog.asksaveasfilename(
            defaultextension=".csv",
            filetypes=[("CSV files", "*.csv")]
        )

        if path:
            try:
                trace.write_trace(path, self.result)
                messagebox.showinfo(
                    "Success", "Trace exported successfully."
                )
            except (ValueError, OSError) as error:
                messagebox.showerror("Export Error", str(error))


def run_app() -> None:
    """Create and run the Tkinter application."""

    root = tk.Tk()
    SchedulingApp(root)
    root.mainloop()
