# Main window: buttons wired through to the plan cards and results panel.
# These run the real planners in the background thread (well under a second each).

import gc
import time
import unittest
from unittest.mock import patch

try:
    import customtkinter as ctk
    from gui import service as sv
    from gui.main_window import App
    from gui.options import OptionsPanel
    from gui.results import ResultsPanel, SemesterCard
except ImportError:          # customtkinter not installed in this interpreter
    ctk = None


@unittest.skipIf(ctk is None, "customtkinter not installed")
class TestMainWindow(unittest.TestCase):
    def setUp(self):
        try:
            self.app = App()
        except Exception as exc:          # no display available
            self.skipTest(f"Tk unavailable: {exc}")
        self.app.withdraw()
        self.app.options.track_box.set("AI & Data Science")
        self.app.options.mtrack_box.set("Calculus Focus")

    def tearDown(self):
        self.app.destroy()
        del self.app
        # Finalise the old window's Tk objects here, on the main thread. Otherwise the
        # next test's planner thread can trigger their cleanup and stall ~30 s waiting
        # on a Tk interpreter that no longer has a main loop.
        gc.collect()

    def wait_until_done(self, timeout=30):
        # run() returns straight away now; pump the Tk event loop until the job lands.
        end = time.time() + timeout
        while self.app.busy:
            if time.time() > end:
                self.fail("planner run did not finish in time")
            self.app.update()
            time.sleep(0.01)
        self.app.update()

    def cards(self):
        return [w for w in self.app.plan.winfo_children() if isinstance(w, SemesterCard)]

    def result_names(self):
        # First cell (algorithm name) of each results row.
        return [row.winfo_children()[0].cget("text")
                for row in self.app.results.rows.winfo_children()
                if isinstance(row, ctk.CTkFrame)]

    def results_message(self):
        # The single grey label ResultsPanel.clear(message) shows.
        return [w.cget("text") for w in self.app.results.rows.winfo_children()
                if isinstance(w, ctk.CTkLabel)]

    def test_uses_real_panels(self):
        # Guards against a placeholder frame overwriting a panel (happened twice).
        self.assertIsInstance(self.app.options, OptionsPanel)
        self.assertIsInstance(self.app.results, ResultsPanel)

    def test_run_csp_shows_six_cards_and_one_row(self):
        self.app.run("csp")
        self.wait_until_done()
        self.assertEqual(len(self.cards()), 6)
        self.assertEqual(self.result_names(), ["CSP"])

    def test_project_management_displays_compulsory_course_instead_of_elective(self):
        self.app.options.track_box.set("Project Management")
        self.app.run("csp")
        self.wait_until_done()
        cards = self.cards()
        codes = [label.cget("text") for card in cards for label in card.course_labels]
        self.assertEqual(len(cards), 6)
        self.assertIn("COMP3101", codes)
        self.assertNotIn("SWEN3145", codes)

    def test_run_replaces_previous_cards(self):
        self.app.run("csp")
        self.wait_until_done()
        self.app.run("greedy")
        self.wait_until_done()
        self.assertEqual(len(self.cards()), 6)
        self.assertEqual(self.result_names(), ["Greedy"])

    def test_benchmark_shows_both_algorithms(self):
        self.app.run_benchmark()
        self.wait_until_done()
        self.assertEqual(len(self.cards()), 6)
        self.assertEqual(self.result_names(), ["CSP", "Greedy"])

    def test_clear_removes_cards_and_rows(self):
        self.app.run("csp")
        self.wait_until_done()
        self.app.clear()
        self.assertEqual(self.cards(), [])
        self.assertEqual(self.result_names(), [])

    def test_selection_text_names_all_three_choices(self):
        text = self.app.selection_text()
        self.assertIn("Computer Science", text)
        self.assertIn("AI & Data Science", text)
        self.assertIn("Math: Calculus Focus", text)

    def test_controls_locked_and_running_message_while_busy(self):
        self.app.run("csp")
        # Checked before the event loop runs, so the job cannot have finished yet.
        self.assertTrue(self.app.busy)
        self.assertEqual(self.app.options.csp_btn.cget("state"), "disabled")
        self.assertEqual(self.app.options.major_box.cget("state"), "disabled")
        self.assertTrue(self.results_message()[0].startswith("Running CSP"))
        self.wait_until_done()

    def test_controls_unlocked_after_run(self):
        self.app.run("csp")
        self.wait_until_done()
        self.assertFalse(self.app.busy)
        self.assertEqual(self.app.options.csp_btn.cget("state"), "normal")
        self.assertEqual(self.app.options.major_box.cget("state"), "normal")

    def test_planner_error_is_shown_and_controls_unlocked(self):
        # A planner exception must not leave the buttons disabled forever.
        with patch.object(sv, "run_plan", side_effect=ValueError("boom")):
            self.app.run("csp")
            self.wait_until_done()
        self.assertEqual(self.results_message(), ["Error: boom"])
        self.assertEqual(self.app.options.csp_btn.cget("state"), "normal")
        self.assertEqual(self.cards(), [])
