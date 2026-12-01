from time import perf_counter
from csp.data import load_courses, load_constraints, load_tracks, get_degree_blueprint, get_track_preferences
from csp.constraints import (
    MATH_PREFIXES, TimetableIndex, build_semesters,
    get_foundation_codes, is_course_offered, prerequisites_satisfied,
    semester_load_valid, validate_semester_plan
)
from csp.course_selection import validate_degree_selection


def greedy_plan(major, courses, constraints, tracks, track=None, years=3,
                include_summer=False, approved_courses=None, allow_unknown=True, *, math_track=None):
    started = perf_counter()
    blueprint = get_degree_blueprint(major, courses, constraints, tracks)
    preferred = get_track_preferences(tracks, track, math_track)
    semesters = build_semesters(years, include_summer)
    timetable = TimetableIndex(courses)
    approved = set(approved_courses or [])
    core = blueprint['required_level1'] + blueprint['required_advanced']
    foundations = get_foundation_codes(constraints)
    blocks = [set(b['options']) if b['type'] == 'choose_one' else {b['code']}
              for b in blueprint['foundation_blocks']]
    targets = blueprint['targets']
    plan = {s['id']: [] for s in semesters}
    selected = set()
    totals = dict(level1=0, advanced=0, foundation=0)
    attempts = 0

    def group(code):
        return 'foundation' if code in foundations else ('level1' if courses[code]['level'] == 1 else 'advanced')

    # Reserve degree credit space for compulsory courses not yet scheduled.
    def fits_target(code):
        g = group(code)
        reserve = sum(courses[c]['credits'] for c in core if c not in selected and c != code and group(c) == g)
        return totals[g] + courses[code]['credits'] + reserve <= targets[g]

    def priority(code):
        return (0 if code in core else 1 if code in foundations else 2,
                courses[code]['level'], preferred.index(code) if code in preferred else len(preferred), code)

    candidates = sorted((c for c in courses if courses[c]['credits'] > 0
        and courses[c]['level'] in (1, 2, 3)
        and (math_track is not None or c[:4] not in MATH_PREFIXES)
        and (not c.startswith('FOUN') or c in foundations)), key=priority)

    prior = set()

    for semester in semesters:
        sid = semester['id']
        part = 'part_1' if semester['year'] == 1 else 'part_2'
        if semester['year'] > 1 and sum(courses[c]['credits'] for c in prior) < constraints['registration_limits']['part_1'].get('min_total_credits_for_part_2', 0):
            continue
        for code in candidates:
            if code in selected:
                continue
            attempts += 1
            if not is_course_offered(code, semester['term'], courses):
                continue
            if not prerequisites_satisfied(code, prior, courses, approved):
                continue
            if not allow_unknown and code in timetable.unknown:
                continue
            if code in foundations:
                if semester['year'] > constraints['foundation_courses']['must_complete_in_year']:
                    continue
                if any(code in b and b & selected for b in blocks):
                    continue
            if not fits_target(code):
                continue
            if not semester_load_valid(plan[sid] + [code], courses, constraints, part):
                continue
            if timetable.clashes[code].intersection(plan[sid]):
                continue

            plan[sid].append(code)
            selected.add(code)
            totals[group(code)] += courses[code]['credits']

        prior.update(plan[sid])

    plan = {s: codes for s, codes in plan.items() if codes}
    codes = [c for values in plan.values() for c in values]

    verified = validate_semester_plan(plan, courses, constraints, semesters, approved_courses=approved, allow_unknown=allow_unknown, expected_courses=codes)
    checked = validate_degree_selection(major, codes, courses, constraints, tracks, approved, math_track=math_track)

    complete = bool(plan) and verified['valid'] and checked['valid']
    tentative = verified['tentative_courses']
    total = sum(totals.values())

    return dict(
        major=major, track=track, math_track=math_track, plan=plan, selected_courses=codes, scheduled_credits=total, required_credits=targets['total'],
        credit_shortfall=max(0, targets['total']-total), complete=complete, success=complete, verified=bool(plan) and verified['valid'], tentative_courses=tentative,
        status=('tentative' if tentative else 'confirmed') if complete else ('partial' if plan and verified['valid'] else 'no_valid_plan'),
        missing_courses=sorted(set(core)-selected), missing_credits={g:max(0, targets[g]-totals[g]) for g in totals},
        unsatisfied_requirements=checked['errors']+verified['errors'], semester_credits={s:sum(courses[c]['credits'] for c in cs) for s,cs in plan.items()},
        nodes_explored=attempts, assignment_attempts=attempts, backtracks=0, execution_time=perf_counter()-started
    )


def make_plan(major, track=None, years=3, include_summer=False, approved_courses=None, allow_unknown=True, *, math_track=None):
    return greedy_plan(
        major, load_courses(), load_constraints(), load_tracks(), track,
        years, include_summer, approved_courses, allow_unknown, math_track=math_track
    )

if __name__ == '__main__':
    import argparse, json
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--major', default='computer_science')
    p.add_argument('--track')
    p.add_argument('--math-track')

    a = p.parse_args()

    result = make_plan(major=a.major, track=a.track, math_track=a.math_track)

    print(json.dumps(result, indent=2))

    raise SystemExit(0 if result['complete'] else 1)
