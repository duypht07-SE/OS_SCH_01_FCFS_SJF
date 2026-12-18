"""Layout regression tests for the Tkinter interface.

The window is created with zero opacity so the tests do not flash a visible
window while the suite runs, but the geometry manager still lays everything out.
"""

import tkinter as tk
import unittest

from src.gui import SchedulingApp


DEFAULT_GEOMETRY = "1050x820"


def _tk_available() -> bool:
    try:
        root = tk.Tk()
    except tk.TclError:
        return False
    root.destroy()
    return True


class _FakeWheelEvent:
    def __init__(self, widget, delta=-120):
        self.widget = widget
        self.delta = delta


@unittest.skipUnless(_tk_available(), "Tkinter display is not available")
class GuiLayoutTests(unittest.TestCase):

    def build(self, geometry):
        root = tk.Tk()
        root.attributes("-alpha", 0.0)
        self.addCleanup(root.destroy)

        app = SchedulingApp(root)
        root.geometry(geometry)
        root.update_idletasks()
        root.update()
        return root, app

    def find_export_frame(self, app):
        for child in app.content.winfo_children():
            if child.winfo_class() != "TFrame":
                continue
            labels = [
                widget.cget("text")
                for widget in child.winfo_children()
                if widget.winfo_class() == "TButton"
            ]
            if labels and all(label.startswith("Export") for label in labels):
                return child
        self.fail("Export button row not found.")

    def visible_band(self, app):
        top = app.canvas.canvasy(0)
        return top, top + app.canvas.winfo_height()

    def test_all_controls_fit_at_default_window_size(self):
        root, app = self.build(DEFAULT_GEOMETRY)

        self.assertLessEqual(
            app.content.winfo_reqheight(),
            app.canvas.winfo_height(),
            "Default window is too short for the whole layout.",
        )

        top, bottom = self.visible_band(app)
        for widget in (app.summary_label, self.find_export_frame(app)):
            self.assertGreaterEqual(widget.winfo_y(), top)
            self.assertLessEqual(widget.winfo_y() + widget.winfo_height(), bottom)

    def test_export_controls_reachable_on_small_window(self):
        root, app = self.build("900x600")

        self.assertGreater(
            app.content.winfo_reqheight(),
            app.canvas.winfo_height(),
            "Small window should require scrolling.",
        )

        app.canvas.yview_moveto(1.0)
        root.update()

        export_frame = self.find_export_frame(app)
        top, bottom = self.visible_band(app)
        self.assertGreaterEqual(export_frame.winfo_y(), top)
        self.assertLessEqual(
            export_frame.winfo_y() + export_frame.winfo_height(), bottom
        )

    def test_content_fills_canvas_width(self):
        root, app = self.build("900x600")
        self.assertEqual(
            app.content.winfo_width(),
            app.canvas.winfo_width(),
        )

    def test_mousewheel_does_not_scroll_page_over_tables(self):
        root, app = self.build("900x600")

        before = app.canvas.yview()
        app._on_mousewheel(_FakeWheelEvent(app.metrics_table))
        self.assertEqual(app.canvas.yview(), before)

    def test_mousewheel_scrolls_page(self):
        root, app = self.build("900x600")

        before = app.canvas.yview()
        app._on_mousewheel(_FakeWheelEvent(app.gantt_canvas))
        self.assertNotEqual(app.canvas.yview(), before)


if __name__ == "__main__":
    unittest.main()
