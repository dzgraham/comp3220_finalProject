from csp.constraints import build_semesters
from csp.data import load_courses, load_tracks, load_constraints
from csp.planner import generate_full_degree_plan
from greedy_algo import make_plan

ALGORITHMS = ["csp", "greedy"]
_courses = load_courses()
_tracks = load_tracks()
_constraints = load_constraints()

def get_choices():
    """Returns choices for options panel"""
    choices = {
        "majors": {v["name"]: key for key, v in _tracks["majors"].items()},
        "tracks": {v["name"]: key for key, v in _tracks["tracks"].items()},
        "math_tracks": {v["name"]: key for key, v in _tracks["math_tracks"].items()}
    }
    
    return choices

def course_title(ccode):
    """Returns course title"""
    if ccode in _courses:
        return _courses[ccode]["title"]
    else:
        return ccode
    
def course_credits(ccode):
    """Returns course credits"""
    if ccode in _courses:
        return _courses[ccode]["credits"]
    else:
        return 0
    
def max_semester_credits(year):
    if year==1:
        sem = "part_1"
    else:
        sem = "part_2"

    return _constraints["registration_limits"][sem]["max_credits_per_semester"]
def semester_ids(years=3, include_summer=False): #defaults: 3yrs, no summer
    """Returns semester IDS for results panel for each semester"""
    return [s["id"] for s in build_semesters(years, include_summer)]

def run_plan(algo_name, major, track=None, math_track=None, years=3, include_summer=False, approved_courses=None, strict_timetable=False):
    #Return to this
    options = dict(
        years=years,
        include_summer = include_summer,
        approved_courses = list(approved_courses or []),
        allow_unknown = not strict_timetable,
        math_track = math_track
    )
    if algo_name=="csp":
        return generate_full_degree_plan(major, track, **options)
    if algo_name=="greedy":
        return make_plan(major, track, **options)
    raise ValueError(f"Unknown algorithm: {algo_name}")