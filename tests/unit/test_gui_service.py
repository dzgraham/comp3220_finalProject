# GUI service layer: dropdown choices, course titles, and semester lists.

import unittest
from unittest.mock import patch

from csp.data import load_tracks
from gui import service


class TestGetChoices(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tracks = load_tracks()
        cls.choices = service.get_choices()

    def test_has_three_categories(self):
        self.assertEqual(set(self.choices), {"majors", "tracks", "math_tracks"})

    def test_names_map_to_planner_keys(self):
        self.assertEqual(self.choices["majors"]["Computer Science"], "computer_science")
        self.assertEqual(self.choices["tracks"]["AI & Data Science"], "ai_data")
        self.assertEqual(self.choices["math_tracks"]["Calculus Focus"], "calculus")

    def test_every_key_in_tracks2_is_offered(self):
        # A duplicate display name would silently drop an option.
        for category in ("majors", "tracks", "math_tracks"):
            with self.subTest(category=category):
                self.assertCountEqual(self.choices[category].values(),
                                      self.tracks[category].keys())

    def test_choices_do_not_include_none(self):
        # "None" is added by the options panel, not the service.
        for category, options in self.choices.items():
            with self.subTest(category=category):
                self.assertNotIn("None", options)
                self.assertNotIn(None, options.values())


class TestCourseTitle(unittest.TestCase):
    def test_known_course(self):
        self.assertEqual(service.course_title("COMP3220"),
                         "Principles of Artificial Intelligence")

    def test_unknown_course_returns_code(self):
        self.assertEqual(service.course_title("XXXX9999"), "XXXX9999")


class TestCourseCredits(unittest.TestCase):
    def test_known_course(self):
        self.assertEqual(service.course_credits("COMP3220"), 3)

    def test_unknown_course_returns_zero(self):
        # Cards add these up, so an unknown code must not turn the total into a string.
        self.assertEqual(service.course_credits("XXXX9999"), 0)


class TestMaxSemesterCredits(unittest.TestCase):
    def test_matches_constraints_file(self):
        self.assertEqual(service.max_semester_credits(1), 18)
        self.assertEqual(service.max_semester_credits(2), 18)

    def test_year_one_uses_part_1_and_later_years_use_part_2(self):
        # Both limits are 18 in the real file, so swap in different ones
        # to prove each year reads the right part (same rule as csp/solver.py).
        fake = {"registration_limits": {
            "part_1": {"max_credits_per_semester": 12},
            "part_2": {"max_credits_per_semester": 18},
        }}
        with patch.object(service, "_constraints", fake):
            self.assertEqual(service.max_semester_credits(1), 12)
            self.assertEqual(service.max_semester_credits(2), 18)
            self.assertEqual(service.max_semester_credits(3), 18)


class TestSemesterIds(unittest.TestCase):
    def test_default_is_three_years_two_terms(self):
        self.assertEqual(service.semester_ids(),
                         ["Y1S1", "Y1S2", "Y2S1", "Y2S2", "Y3S1", "Y3S2"])

    def test_summer_adds_third_term(self):
        self.assertEqual(service.semester_ids(years=1, include_summer=True),
                         ["Y1S1", "Y1S2", "Y1S3"])

    def test_invalid_years_raises(self):
        with self.assertRaises(ValueError):
            service.semester_ids(years=0)
