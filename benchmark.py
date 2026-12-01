import argparse
import csv
from statistics import median
from csp.data import load_courses, load_constraints, load_tracks
from csp.planner import plan_degree
from greedy_algo import greedy_plan

CASES = [
    ('computer_science', 'ai_data', None),
    ('computer_science', 'ai_data', 'calculus'),
    ('information_technology', 'web_systems', 'statistics'),
    ('cybersecurity', None, None),
]


def benchmark(repeats=3, max_nodes=20000, output='benchmark_results.csv', cases=None):
    if cases is None: cases = CASES
    if repeats < 1: raise ValueError('repeats must be positive')
    courses, constraints, tracks = load_courses(), load_constraints(), load_tracks()
    rows = []

    for major, track, math in cases:
        for algorithm, fn in [('CSP', plan_degree), ('Greedy', greedy_plan)]:
            times = []
            for run in range(1, repeats+1):
                options = {'math_track':math, 'years':3, 'allow_unknown':True}
                if algorithm == 'CSP': options['max_nodes'] = max_nodes
                result = fn(major,courses,constraints,tracks,track,**options)
                row = dict(
                    major=major,track=track,math_track=math,algorithm=algorithm,run=run,
                    seconds=result['execution_time'], courses_scheduled=len(result['selected_courses']),
                    credits=result['scheduled_credits'], shortfall=result['credit_shortfall'],
                    complete=result['complete'],verified=result['verified'],status=result['status'],
                    search_choices=result['nodes_explored'],backtracks=result['backtracks'],
                    selection_nodes=result.get('selection_nodes',''),scheduling_nodes=result.get('scheduling_nodes',''),
                    assignment_attempts=result.get('assignment_attempts',''),limit_reached=result.get('limit_reached',False)
                )
                rows.append(row)
                times.append(row['seconds'])
            print(f'{major} / {track} / {math} | {algorithm}: median {median(times):.6f}s; '
                  f'{row["courses_scheduled"]} courses; {row["credits"]} credits; {row["status"]}; '
                  f'{row["search_choices"]} choices; verified={row["verified"]}')

    with open(output,'w',newline='',encoding='utf-8') as f:
        writer = csv.DictWriter(f,fieldnames=list(rows[0]))
        writer.writeheader(); writer.writerows(rows)
    return rows

if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--output',default='benchmark_results.csv')

    a=p.parse_args()
    benchmark(output=a.output)
