# Options panel: dropdown contents and defaults.

import unittest

try:
    import customtkinter as ctk
    from gui.options import OptionsPanel
except ImportError:          # customtkinter not installed in this interpreter
    ctk = None


@unittest.skipIf(ctk is None, "customtkinter not installed")
class TestOptionsPanel(unittest.TestCase):
    def setUp(self):
        try:
            self.root = ctk.CTk()
        except Exception as exc:          # no display available
            self.skipTest(f"Tk unavailable: {exc}")
        self.root.withdraw()              # never show the window
        self.panel = OptionsPanel(self.root,
                                  on_run=lambda algo: None,
                                  on_benchmark=lambda: None,
                                  on_clear=lambda: None)

    def tearDown(self):
        self.root.destroy()

    def test_major_default_is_first_major(self):
        self.assertEqual(self.panel.major_box.get(), "Computer Science")

    def test_track_and_math_default_to_none(self):
        self.assertEqual(self.panel.track_box.get(), "None")
        self.assertEqual(self.panel.mtrack_box.get(), "None")

    def test_dropdown_lengths(self):
        self.assertEqual(len(self.panel.major_box.cget("values")), 4)
        self.assertEqual(len(self.panel.track_box.cget("values")), 13)   # 12 + None
        self.assertEqual(len(self.panel.mtrack_box.cget("values")), 6)   # 5 + None

    def test_none_maps_to_python_none(self):
        self.assertIsNone(self.panel.tracks["None"])
        self.assertIsNone(self.panel.math_tracks["None"])

    def controls(self):
        p = self.panel
        return (p.csp_btn, p.greedy_btn, p.benchmark_btn, p.clear_btn,
                p.major_box, p.track_box, p.mtrack_box)

    def test_set_busy_disables_every_control(self):
        self.panel.set_busy(True)
        for widget in self.controls():
            with self.subTest(widget=widget):
                self.assertEqual(widget.cget("state"), "disabled")

    def test_set_busy_false_enables_every_control(self):
        self.panel.set_busy(True)
        self.panel.set_busy(False)
        for widget in self.controls():
            with self.subTest(widget=widget):
                self.assertEqual(widget.cget("state"), "normal")

    def test_get_values_returns_planner_keys(self):
        self.panel.track_box.set("AI & Data Science")
        self.panel.mtrack_box.set("Calculus Focus")
        self.assertEqual(self.panel.get_values(), {
            "major": "computer_science", "track": "ai_data", "math_track": "calculus"})

    def test_get_values_defaults_give_none(self):
        self.assertEqual(self.panel.get_values(), {
            "major": "computer_science", "track": None, "math_track": None})
