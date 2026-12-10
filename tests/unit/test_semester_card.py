# Results panel: semester ID helpers and a single semester card.

import unittest

try:
    import customtkinter as ctk
    from gui.results import PILL_COLOURS, SemesterCard, parse_sid, semester_label
except ImportError:          # customtkinter not installed in this interpreter
    ctk = None


@unittest.skipIf(ctk is None, "customtkinter not installed")
class TestSemesterIdHelpers(unittest.TestCase):
    def test_parse_sid(self):
        self.assertEqual(parse_sid("Y1S1"), (1, 1))
        self.assertEqual(parse_sid("Y3S2"), (3, 2))
        self.assertEqual(parse_sid("Y2S3"), (2, 3))      # summer

    def test_regular_semester_label(self):
        self.assertEqual(semester_label("Y1S1"), "Year 1 Semester 1")
        self.assertEqual(semester_label("Y3S2"), "Year 3 Semester 2")

    def test_term_three_is_summer(self):
        self.assertEqual(semester_label("Y1S3"), "Year 1 Summer")


@unittest.skipIf(ctk is None, "customtkinter not installed")
class TestSemesterCard(unittest.TestCase):
    COURSES = ["COMP1126", "MATH1142", "FOUN1014"]

    def setUp(self):
        try:
            self.root = ctk.CTk()
        except Exception as exc:          # no display available
            self.skipTest(f"Tk unavailable: {exc}")
        self.root.withdraw()

    def tearDown(self):
        self.root.destroy()

    def make_card(self, courses, credits, sid="Y1S1", max_credits=18, tentative=()):
        card = SemesterCard(self.root, sid, courses, credits, max_credits, tentative)
        self.root.update_idletasks()
        return card

    def card_label_texts(self, card):
        # Labels placed directly on the card (heading, credit total, "No courses").
        return [w.cget("text") for w in card.winfo_children()
                if isinstance(w, ctk.CTkLabel) and w.winfo_manager()]

    def pill_texts(self, label):
        # Both labels inside one course pill: [code, credits].
        return [w.cget("text") for w in label.master.winfo_children()
                if isinstance(w, ctk.CTkLabel)]

    def test_heading_shows_year_then_semester(self):
        texts = self.card_label_texts(self.make_card(self.COURSES, 9, sid="Y2S1"))
        self.assertEqual(texts[:2], ["Year 2", "Semester 1"])

    def test_summer_heading(self):
        texts = self.card_label_texts(self.make_card([], 0, sid="Y1S3"))
        self.assertEqual(texts[:2], ["Year 1", "Summer"])

    def test_one_pill_per_course_showing_code(self):
        card = self.make_card(self.COURSES, 9)
        codes = [label.cget("text") for label in card.course_labels]
        self.assertEqual(codes, self.COURSES)

    def test_pill_shows_course_credits(self):
        card = self.make_card(self.COURSES, 9)
        self.assertEqual(self.pill_texts(card.course_labels[0]), ["COMP1126", "3 cr"])

    def test_math_pills_are_gold_and_others_blue(self):
        card = self.make_card(self.COURSES, 9)
        comp, math, _ = card.course_labels
        self.assertEqual(comp.master.cget("fg_color"), PILL_COLOURS["default"][0])
        self.assertEqual(math.master.cget("fg_color"), PILL_COLOURS["math"][0])

    def test_only_tentative_courses_are_marked(self):
        card = self.make_card(self.COURSES, 9, tentative=["FOUN1014"])
        comp, math, foun = [label.cget("text") for label in card.course_labels]
        self.assertFalse(comp.endswith("*"))
        self.assertFalse(math.endswith("*"))
        self.assertTrue(foun.endswith("*"))

    def test_bar_shows_credit_fraction(self):
        self.assertAlmostEqual(self.make_card(self.COURSES, 9).bar.get(), 0.5, places=2)
        self.assertAlmostEqual(self.make_card(self.COURSES, 18).bar.get(), 1.0, places=2)

    def test_bar_is_capped_when_over_limit(self):
        self.assertAlmostEqual(self.make_card(self.COURSES, 21).bar.get(), 1.0, places=2)

    def test_credit_total_shown_once(self):
        texts = self.card_label_texts(self.make_card(self.COURSES, 9))
        totals = [t for t in texts if t.startswith("9 / 18")]
        self.assertEqual(totals, ["9 / 18 cr"])

    def test_empty_semester_shows_no_courses(self):
        card = self.make_card([], 0)
        self.assertEqual(card.course_labels, [])
        self.assertIn("No courses", self.card_label_texts(card))
