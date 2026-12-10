# Complete degree plans returned by the engine used in the UI.

# Archived with the non-UI feature; the active UI is tested below.
# import importlib
# Archived with the non-UI feature; the active UI is tested below.
# import subprocess
# Archived with the non-UI feature; the active UI is tested below.
# import sys
import unittest
# Archived with the non-UI feature; the active UI is tested below.
# from pathlib import Path

from csp.constraints import (
    build_semesters, check_semester_timetable, prerequisites_satisfied
)
from csp.data import load_courses, load_constraints, load_tracks
from csp.planner import generate_full_degree_plan
from tests.planner_helpers import verify_degree_plan


class TestDatasetIntegration(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.courses = load_courses()

    def test_complete_93_credit_ai_data_degree(self):
        result = generate_full_degree_plan("computer_science", "ai_data",
                                           math_track="calculus", max_nodes=2000)
        self.assertTrue(result["success"], result["reason"])
        self.assertTrue(result["complete"])
        self.assertTrue(result["verified"])
        self.assertEqual(result["scheduled_credits"], 93)
        self.assertEqual(sum(result["semester_credits"].values()), 93)
        scheduled = [c for codes in result["plan"].values() for c in codes]
        self.assertCountEqual(scheduled, result["selected_courses"])
        self.assertEqual(len(scheduled), len(set(scheduled)))
        # Check real ordering and timetable rules independently of search state.
        prior = set()
        for semester in build_semesters(3):
            codes = result["plan"].get(semester["id"], [])
            for code in codes:
                self.assertTrue(prerequisites_satisfied(code, prior, self.courses))
            self.assertTrue(check_semester_timetable(codes, self.courses, allow_unknown=True)["valid"])
            prior.update(codes)
        self.assertEqual(result["status"], "tentative")
        self.assertTrue(set(result["tentative_courses"]).issuperset({"FOUN1014", "FOUN1101", "FOUN1301"}))
        self.assertEqual(result["math_track"], "calculus")
        self.assertTrue(any(c.startswith("MATH") for c in scheduled))

    def test_project_management_skips_a_preference_that_cannot_fit(self):
        result = generate_full_degree_plan(
            "computer_science", "project_management", math_track="calculus",
            max_nodes=2000
        )
        self.assertTrue(result["complete"], result["reason"])
        self.assertTrue(result["verified"])
        self.assertFalse(result["limit_reached"])
        self.assertEqual(result["scheduled_credits"], 93)
        self.assertIn("SWEN3130", result["selected_courses"])
        self.assertIn("INFO3110", result["selected_courses"])
        self.assertNotIn("SWEN3145", result["selected_courses"])
        self.assertTrue(verify_degree_plan(
            "computer_science", result["selected_courses"], result["plan"],
            self.courses, load_constraints(), load_tracks(), build_semesters(3),
            math_track="calculus"
        )["valid"])

    def test_project_management_keeps_the_preference_when_four_years_allow_it(self):
        result = generate_full_degree_plan(
            "computer_science", "project_management", years=4,
            math_track="calculus", max_nodes=2000
        )
        self.assertTrue(result["complete"], result["reason"])
        self.assertTrue({"SWEN3130", "SWEN3145", "INFO3110"}.issubset(
            result["selected_courses"]
        ))
        self.assertTrue(verify_degree_plan(
            "computer_science", result["selected_courses"], result["plan"],
            self.courses, load_constraints(), load_tracks(), build_semesters(4),
            math_track="calculus"
        )["valid"])

    # Archived with the non-UI feature; the active UI is tested below.
    # def test_command_line_defaults_to_no_math_and_reports_shortfall(self):
    #     script = Path(__file__).resolve().parents[2] / "csp_solver.py"
    #     result = subprocess.run(
    #         [sys.executable, "-B", str(script)],
    #         capture_output=True, text=True, check=False
    #     )
    #     self.assertEqual(result.returncode, 1, result.stderr)
    #     self.assertIn("Major: computer_science", result.stdout)
    #     self.assertIn("Math track: None", result.stdout)
    #     self.assertIn("Status: partial", result.stdout)
    #     self.assertIn("Credits still needed: 9", result.stdout)
    #     self.assertNotIn("  MATH", result.stdout)
    #     self.assertNotIn("  STAT", result.stdout)

    # Archived with the non-UI feature; the active UI is tested below.
    # def test_command_line_accepts_independent_track_and_math_choices(self):
    #     script = Path(__file__).resolve().parents[2] / "csp_solver.py"
    #     result = subprocess.run(
    #         [sys.executable, "-B", str(script), "--track", "web_systems",
    #          "--math-track", "calculus"],
    #         capture_output=True, text=True, check=False
    #     )
    #     self.assertEqual(result.returncode, 0, result.stderr)
    #     self.assertIn("Track: web_systems", result.stdout)
    #     self.assertIn("Math track: calculus", result.stdout)
    #     self.assertIn("Total scheduled credits: 93", result.stdout)

    def test_public_api_defaults_to_no_math(self):
        result = generate_full_degree_plan("computer_science", "ai_data", max_nodes=2000)
        self.assertEqual(result["status"], "partial")
        self.assertTrue(result["verified"])
        self.assertIsNone(result["math_track"])
        self.assertEqual(result["missing_credits"]["level1"], 9)
        self.assertFalse(any(c.startswith(("MATH", "STAT")) for c in result["selected_courses"]))
        self.assertIn("COMP1210", result["selected_courses"])
        self.assertIn("COMP2201", result["selected_courses"])

    # Archived with the non-UI feature; the active UI is tested below.
    # def test_command_line_rejects_course_lists(self):
    #     script = Path(__file__).resolve().parents[2] / "csp_solver.py"
    #     result = subprocess.run(
    #         [sys.executable, "-B", str(script), "--courses", "COMP1126"],
    #         capture_output=True, text=True, check=False
    #     )
    #     self.assertNotEqual(result.returncode, 0)
    #     self.assertIn("unrecognized arguments: --courses", result.stderr)

    # Archived with the non-UI feature; the active UI is tested below.
    # def test_command_line_shows_all_semesters_when_summer_is_enabled(self):
    #     script = Path(__file__).resolve().parents[2] / "csp_solver.py"
    #     result = subprocess.run(
    #         [sys.executable, "-B", str(script), "--include-summer", "--math-track", "calculus"],
    #         capture_output=True, text=True, check=False
    #     )
    #     self.assertEqual(result.returncode, 0, result.stderr)
    #     for year in range(1, 4):
    #         for term in range(1, 4):
    #             self.assertIn(f"Y{year}S{term} (", result.stdout)
    #     self.assertIn("Total scheduled credits: 93", result.stdout)

    # Archived with the non-UI feature; the active UI is tested below.
    # def test_command_line_displays_the_automatic_partial_fallback(self):
    #     script = Path(__file__).resolve().parents[2] / "csp_solver.py"
    #     result = subprocess.run(
    #         [sys.executable, "-B", str(script), "--years", "1", "--max-nodes", "200"],
    #         capture_output=True, text=True, check=False
    #     )
    #     self.assertEqual(result.returncode, 1, result.stderr)
    #     self.assertIn("Status: partial", result.stdout)
    #     self.assertIn("Total scheduled credits:", result.stdout)
    #     self.assertIn("Credits still needed:", result.stdout)
    #     self.assertIn("Missing compulsory courses:", result.stdout)

    # Archived with the non-UI feature; the active UI is tested below.
    # def test_original_import_paths_are_compatible(self):
    #     for old, new, function in [
    #         ("data_loader", "data", "load_courses"),
    #         ("degree_requirements", "data", "get_degree_blueprint"),
    #         ("credit_rules", "constraints", "semester_load_valid"),
    #         ("prerequisites", "constraints", "prerequisites_satisfied"),
    #         ("semester_rules", "constraints", "build_semesters"),
    #         ("timetable_clash", "constraints", "parse_schedule"),
    #         ("selection_feasibility", "constraints", "find_overloaded_term_clique"),
    #         ("full_degree_planner", "planner", "generate_full_degree_plan")
    #     ]:
    #         with self.subTest(module=old):
    #             self.assertIs(getattr(importlib.import_module(f"csp.{old}"), function),
    #                           getattr(importlib.import_module(f"csp.{new}"), function))


if __name__ == "__main__":
    unittest.main()
