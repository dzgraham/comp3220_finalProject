"""Test-only wrappers for exercising and independently verifying the UI's CSP engine."""

from csp.constraints import validate_semester_plan
from csp.course_selection import search_degree_courses, validate_degree_selection
from csp.search import SearchBudget


def verify_degree_plan(major, selected_courses, plan, courses, constraints, tracks,
                       semesters, approved_courses=None, allow_unknown=True, *, math_track=None):
    # Verify actual courses and semesters independently of search caches.
    # Check graduation requirements and semester assignments separately.

    selection = validate_degree_selection(
        major, selected_courses, courses, constraints, tracks, approved_courses,
        math_track=math_track
    )

    schedule = validate_semester_plan(
        plan, courses, constraints, semesters, approved_courses=approved_courses,
        allow_unknown=allow_unknown, expected_courses=selected_courses
    )

    errors = selection["errors"] + schedule["errors"]

    return {"valid": not errors, "errors": errors,
            "tentative_courses": schedule["tentative_courses"]}


def select_degree_courses(major, courses, constraints, tracks, track=None,
                          approved_courses=None, years=3, max_nodes=20000,
                          include_summer=False, allow_unknown=True, *, math_track=None):
    """Return the first academically valid selection without scheduling it."""
    budget = SearchBudget(max_nodes)
    outcome = search_degree_courses(
        major, courses, constraints, tracks, track, approved_courses, years,
        max_nodes, include_summer, allow_unknown, math_track=math_track, _budget=budget
    )
    if budget.limit_reached:
        raise ValueError("Search limit reached during course selection")
    if not outcome["selections"]:
        raise ValueError("No valid degree course selection")
    return outcome["selections"][0]


def find_degree_selections(major, courses, constraints, tracks, track=None,
                          approved_courses=None, years=3, max_nodes=20000,
                          include_summer=False, allow_unknown=True, *, math_track=None):
    """Return a normal list of all selections found within the node budget."""
    budget = SearchBudget(max_nodes)
    outcome = search_degree_courses(
        major, courses, constraints, tracks, track, approved_courses, years,
        max_nodes, include_summer, allow_unknown, math_track=math_track,
        find_all=True, _budget=budget
    )
    if budget.limit_reached:
        raise ValueError("Search limit reached before all course selections were checked")
    return outcome["selections"]


iter_degree_selections = find_degree_selections
