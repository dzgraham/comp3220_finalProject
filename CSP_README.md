# Constraint Satification Problem (CSP) Algorithm 

This CSP algorithm uses backtracking and MRV (Minimum Remaining Value) to generate a three-year degree plan. It targets **93 credits** broken up into 24 Level 1 credits, 60 Level 2/3 credits, and 9 foundation credits.
If a full degree cannot be completed, it keeps a verified partial plan when available and reports the missing requirements.

Requires **Python 3.10+** and the GUI dependency in `requirements.txt`.

## Run

Set up the environment from the project folder if needed:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

Launch the app:

```powershell
.\.venv\Scripts\python.exe app.py
```

Choose a major, computing track, and optional math field, then click **Run CSP Planner**.
For a 93-credit example, choose **Computer Science**, **Project Management**, and
**Calculus Focus**. The UI uses three years and six semesters. The CSP command-line
launcher and its flags are retained as comments in the source.

| Major | Planner value |
| --- | --- |
| Computer Science (default) | `computer_science` |
| Information Technology | `information_technology` |
| Cybersecurity | `cybersecurity` |
| Software Engineering | `software_engineering` |

Majors define compulsory courses and elective requirements. Tracks prioritize electives
for any major without changing compulsory requirements. Options come from `tracks2.json`.

| UI field | Values |
| --- | --- |
| Computing Track | None, or any specialization in `tracks2.json` |
| Math field | None, Linear Algebra, Statistics, Calculus Focus, Abstract Algebra, Discrete Mathematics |

The optional math field works independently of the computing track. It enables MATH/STAT
courses and their prerequisites, prioritizing the selected area's electives.
Without it, MATH/STAT courses are excluded but `COMP1210` and `COMP2201` remain compulsory.

Without the math track, the degree plan provides only 15 of the required 24 Level 1 credits.
The default Computer Science plan therefore returns 84 credits and a partial status. 

All selections must satisfy prerequisites, credit requirements, and timetable rules.
When an unavoidable clash involves a compulsory course and an elective, the full-degree
search keeps the compulsory course and tries another elective. For example, `SWEN3145`
is an elective for Computer Science and clashes with compulsory `COMP3101`, so the solver skips `SWEN3145` and retains `COMP3101`.

The UI has no controls for summer terms, departmental approvals, strict timetable
mode, or changing the number of years. Approval requirements are still enforced;
for example, Software Engineering cannot be completed without approval for `COMP3911`.

## Results

- `complete` and `success`: true only when every degree requirement is met.
- `verified`: the returned schedule passes its semester constraints.
- `status`: `confirmed` or `tentative` for a complete degree, `partial` for a
  valid incomplete plan, or `infeasible` / `limit_reached` when no plan is returned.
- `missing_courses`, `missing_credits`, `credit_shortfall`, and
  `unsatisfied_requirements`: what is still needed.
- `nodes_explored`, `backtracks`, and `execution_time`: search statistics.
- `major`, `track`, and `math_track`: selected planning options; omitted tracks are `None`.

A complete plan is marked **`tentative`** when it meets all degree requirements,
including the 93-credit target, but includes courses with missing or TBA class
times. The solver allows unknown times by default and checks all known timetable
clashes. It cannot guarantee that courses with unknown times will not clash once
their times are provided.

Please note that these foundation courses have unknown times:

- `FOUN1014` or `FOUN1019`
- `FOUN1101`
- `FOUN1301`

These courses are listed in `tentative_courses` and marked with an asterisk in the
UI. `timetable_status` also records whether
the timetable is tentative. Once all scheduled courses have known, clash-free
times and all degree requirements are met, a generated plan can be marked
**`confirmed`**.

All CSP searches share the 20,000-node budget. `full_search_status` describes the full-degree
attempt; reaching a limit does not prove impossibility. A limited search may
return a partial plan or no plan, and does not guarantee the largest partial
schedule. The UI reports incomplete plans with their credit shortfall.

## Project structure

| Module | Purpose |
| --- | --- |
| `csp/data.py` | Load datasets and degree requirements |
| `csp/constraints.py` | Prerequisites, credits, offerings, and timetable checks |
| `csp/course_selection.py` | Backtracking course selection |
| `csp/solver.py` | Semester assignment and partial fallback |
| `csp/planner.py` | Coordinate searches and verify results |
| `csp/search.py` | Shared budget and statistics |
| `app.py` | Desktop app launcher |
| `gui/` | Options, planner service, semester cards, and comparison results |
| `csp_solver.py` | Commented standalone command-line launcher |

Test-only selection and verification wrappers live in `tests/planner_helpers.py`;
their former definitions remain commented in the planner modules.

