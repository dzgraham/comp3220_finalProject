# CSP problem finder: runs every major/track/math combination with the default
# budget and reports the ones that return (almost) nothing or take too long.
# A full run takes roughly 15-20 minutes, so it only runs with RUN_SLOW_TESTS=1.
# Each problem combination shows up as its own failing subtest.

import itertools
import os
import time
import unittest

from gui import service as sv

SLOW = os.environ.get("RUN_SLOW_TESTS") == "1"

MIN_CREDITS = 84    # below the dataset ceiling for a run with no math track
MAX_SECONDS = 10    # longer than this feels frozen to a user


def all_combinations():
    ch = sv.get_choices()
    return itertools.product(ch["majors"].values(),
                             [None] + list(ch["tracks"].values()),
                             [None] + list(ch["math_tracks"].values()))


@unittest.skipUnless(SLOW, "set RUN_SLOW_TESTS=1 to run the CSP problem finder")
class TestCspProblemCombinations(unittest.TestCase):
    def test_every_combination_returns_a_usable_plan_in_time(self):
        problems = []
        for major, track, math in all_combinations():
            start = time.perf_counter()
            r = sv.run_plan("csp", major, track, math)
            seconds = time.perf_counter() - start
            hit_limit = r.get("full_search_status") == "limit_reached"
            summary = (f"{r['status']} {r['scheduled_credits']} credits "
                       f"{seconds:.1f} s limit_reached={hit_limit}")
            with self.subTest(major=major, track=track, math=math, result=summary):
                self.assertGreaterEqual(r["scheduled_credits"], MIN_CREDITS, "returned too little")
                self.assertLessEqual(seconds, MAX_SECONDS, "took too long")
                self.assertFalse(hit_limit, "ran out of search budget")
            if r["scheduled_credits"] < MIN_CREDITS or seconds > MAX_SECONDS or hit_limit:
                problems.append((major, track, math, summary))
        print(f"\n{len(problems)} problem combinations:")
        for p in problems:
            print("  ", *p)