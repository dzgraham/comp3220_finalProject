# Results panel: the summary rows shown after a run or a benchmark.

import unittest

try:
    import customtkinter as ctk
    from gui.results import ResultsPanel
except ImportError:          # customtkinter not installed in this interpreter
    ctk = None


def fake_result(complete=True, status="complete", shortfall=0, time=0.1234,
                plan=None, tentative=()):
    # Only the fields ResultsPanel reads, so no planner has to run.
    return {
        "complete": complete,
        "status": status,
        "credit_shortfall": shortfall,
        "execution_time": time,
        "plan": {"Y1S1": ["COMP1126", "COMP1127"], "Y1S2": ["COMP1161"]} if plan is None else plan,
        "tentative_courses": list(tentative),
    }


@unittest.skipIf(ctk is None, "customtkinter not installed")
class TestResultsPanel(unittest.TestCase):
    def setUp(self):
        try:
            self.root = ctk.CTk()
        except Exception as exc:          # no display available
            self.skipTest(f"Tk unavailable: {exc}")
        self.root.withdraw()
        self.panel = ResultsPanel(self.root)

    def tearDown(self):
        self.root.destroy()

    def row_texts(self):
        # One list of cell texts per result row.
        return [[w.cget("text") for w in row.winfo_children()]
                for row in self.panel.rows.winfo_children()
                if isinstance(row, ctk.CTkFrame)]

    def test_starts_empty(self):
        self.assertEqual(self.row_texts(), [])
        self.assertEqual(self.panel.subtitle.cget("text"), "")

    def test_single_run_shows_one_row(self):
        self.panel.show([("csp", fake_result())], "CSP · Computer Science")
        self.assertEqual(len(self.row_texts()), 1)
        self.assertEqual(self.panel.subtitle.cget("text"), "CSP · Computer Science")

    def test_benchmark_shows_one_row_per_algorithm(self):
        self.panel.show([("csp", fake_result()), ("greedy", fake_result())], "Benchmark")
        names = [row[0] for row in self.row_texts()]
        self.assertEqual(names, ["CSP", "Greedy"])

    def test_counts_courses_across_semesters(self):
        self.panel.show([("csp", fake_result())], "")
        self.assertEqual(self.row_texts()[0][1], "3 courses scheduled")

    def test_time_is_in_seconds_to_two_places(self):
        self.panel.show([("csp", fake_result(time=0.1234))], "")
        self.assertEqual(self.row_texts()[0][2], "0.12 s execution time")

    def test_message_complete(self):
        self.panel.show([("csp", fake_result())], "")
        self.assertEqual(self.row_texts()[0][3], "All requirements met")

    def test_message_complete_with_tentative_courses(self):
        self.panel.show([("csp", fake_result(tentative=["FOUN1014"]))], "")
        self.assertEqual(self.row_texts()[0][3], "All requirements met (some times TBC)")

    def test_message_partial(self):
        result = fake_result(complete=False, status="partial", shortfall=6)
        self.panel.show([("greedy", result)], "")
        self.assertEqual(self.row_texts()[0][3], "Partial plan 6 credits short")

    def test_message_limit_reached(self):
        result = fake_result(complete=False, status="limit_reached", shortfall=93)
        self.panel.show([("csp", result)], "")
        self.assertEqual(self.row_texts()[0][3],
                         "Search limit reached, try different choices 93 credits short")

    def test_partial_that_hit_the_limit_shows_limit_message(self):
        # CSP can stop at its node budget after placing a few courses: status is
        # "partial" but full_search_status says the limit was reached.
        result = fake_result(complete=False, status="partial", shortfall=75)
        result["full_search_status"] = "limit_reached"
        self.panel.show([("csp", result)], "")
        self.assertEqual(self.row_texts()[0][3],
                         "Search limit reached, try different choices 75 credits short")

    def test_message_infeasible(self):
        result = fake_result(complete=False, status="infeasible", shortfall=12)
        self.panel.show([("csp", result)], "")
        self.assertEqual(self.row_texts()[0][3], "No valid plan for these choices 12 credits short")

    def test_message_unknown_status_falls_back_to_code(self):
        result = fake_result(complete=False, status="something_new", shortfall=3)
        self.panel.show([("csp", result)], "")
        self.assertEqual(self.row_texts()[0][3], "something_new 3 credits short")

    def test_missing_plan_counts_zero_courses(self):
        # Guards the `or {}` fallback for a run that returns no plan.
        result = fake_result(complete=False, status="no_valid_plan", shortfall=93, plan={})
        result["plan"] = None
        self.panel.show([("greedy", result)], "")
        self.assertEqual(self.row_texts()[0][1], "0 courses scheduled")

    def test_show_replaces_previous_rows(self):
        self.panel.show([("csp", fake_result()), ("greedy", fake_result())], "")
        self.panel.show([("csp", fake_result())], "")
        self.assertEqual(len(self.row_texts()), 1)

    def test_clear_restores_empty_state(self):
        self.panel.show([("csp", fake_result())], "CSP")
        self.panel.clear()
        self.assertEqual(self.row_texts(), [])
        self.assertEqual(self.panel.subtitle.cget("text"), "")
        labels = [w.cget("text") for w in self.panel.rows.winfo_children()]
        self.assertEqual(labels, ["Run a planner to see results"])

    def test_clear_with_custom_message(self):
        # Used for "Running ..." and "Error: ..." while the planner works in the background.
        self.panel.show([("csp", fake_result())], "CSP")
        self.panel.clear("Running CSP")
        self.assertEqual(self.row_texts(), [])
        labels = [w.cget("text") for w in self.panel.rows.winfo_children()]
        self.assertEqual(labels, ["Running CSP"])
