# GUI service layer: running both planners with GUI-style options.

import unittest

from gui import service


class TestRunPlan(unittest.TestCase):
    def test_csp_complete_with_ai_and_calculus(self):
        result = service.run_plan("csp", "computer_science", "ai_data", "calculus")
        self.assertTrue(result["complete"], result.get("reason"))
        self.assertEqual(result["status"], "tentative")
        self.assertEqual(result["scheduled_credits"], 93)

    def test_project_management_keeps_compulsory_course_in_six_semesters(self):
        result = service.run_plan("csp", "computer_science", "project_management", "calculus")
        self.assertTrue(result["complete"], result.get("reason"))
        self.assertEqual(result["scheduled_credits"], 93)
        self.assertIn("COMP3101", result["selected_courses"])
        self.assertNotIn("SWEN3145", result["selected_courses"])
        self.assertTrue(set(result["plan"]).issubset(service.semester_ids()))

    def test_strict_timetable_rejects_unknown_times(self):
        # Foundation courses have no times, so strict mode cannot finish the degree.
        # Guards against the earlier inverted allow_unknown bug.
        result = service.run_plan("csp", "computer_science", "ai_data", "calculus",
                                  strict_timetable=True)
        self.assertFalse(result["complete"])
        self.assertEqual(result["status"], "partial")

    def test_greedy_returns_same_result_shape(self):
        result = service.run_plan("greedy", "computer_science", "ai_data", "calculus")
        for key in ("plan", "status", "scheduled_credits", "credit_shortfall",
                    "complete", "execution_time"):
            with self.subTest(key=key):
                self.assertIn(key, result)

    def test_none_track_and_math_are_accepted(self):
        result = service.run_plan("csp", "computer_science", None, None)
        self.assertEqual(result["track"], None)
        self.assertEqual(result["math_track"], None)

    def test_unknown_algorithm_raises(self):
        with self.assertRaises(ValueError):
            service.run_plan("CSP", "computer_science")   # case-sensitive

    def test_unknown_major_raises(self):
        with self.assertRaises(ValueError):
            service.run_plan("csp", "not_a_major")
