# AI-Based Degree Planner

A desktop application that plans a three-year, six-semester degree for first-year Computing
students. Choose a major, a computing track and an optional math field, and the app
builds a semester-by-semester plan using a CSP planner or a Greedy algorithm, or
compares the two.

## Overview

The planner targets a complete 93-credit degree: 24 Level 1 credits, 60 Level 2/3
credits and 9 foundation credits, while respecting prerequisites, semester offerings,
timetable clashes and an 18-credit limit per semester.

Two algorithms are provided:

- **CSP planner**: backtracking search with MRV (Minimum Remaining Values). It can undo
  earlier choices to find a complete plan, and returns a verified partial plan when a
  full degree is not possible. See [CSP_README.md](CSP_README.md).
- **Greedy algorithm**: a fast baseline that fills each semester in priority order
  without backtracking. See [GREEDY_README.md](GREEDY_README.md).

## Application Flow

1. The user picks a **Major**, a **Computing Track** and optionally a **Math field**,
   then clicks a run button.
2. The GUI reads the choices and locks the buttons and dropdowns while the run is in progress.
3. The selected planner runs on a background thread, so the window stays responsive.
4. When the planner finishes, the GUI picks up the result (checked every 100 ms)
   and unlocks the controls.
5. The **Degree Plan** shows one card per semester, and **Results** shows a summary row
   for each algorithm.

```
Options panel -> gui/service.py -> CSP or Greedy planner (background thread)
                                          |
             Degree Plan cards + Results  <-  result queue
```

## Project Structure

| Path | Purpose |
| --- | --- |
| `app.py` | Starts the GUI |
| `gui/main_window.py` | Window layout, background thread and result handling |
| `gui/options.py` | Dropdowns and buttons |
| `gui/results.py` | Semester cards and the results panel |
| `gui/service.py` | Connects the GUI to the planners and the data files |
| `gui/theme.json` | Colours for light and dark mode |
| `csp/`, `csp_solver.py` | CSP planner and its command-line entry point |
| `greedy_algo.py`, `benchmark.py` | Greedy planner and the algorithm comparison |
| `courses.csv`, `constraints.json`, `tracks2.json` | Course catalogue, degree rules, majors and tracks |
| `tests/unit`, `tests/integration` | Automated tests |

## Key Features

- **Three choices:** any major can be combined with any computing track and an optional math field.
- **Run CSP, run Greedy or run a Benchmark:** the benchmark runs both and shows them
  side by side (the plan shown is CSP's).
- **Semester cards:** each card shows the semester's courses, credits and a bar
  showing how close it is to the 18-credit limit. Math courses are shown in gold;
  `*` marks a course whose class times are not yet confirmed.
- **Results summary:** for each algorithm, the courses scheduled, execution time and
  whether all requirements were met, or why not (partial plan, search limit reached).
- **Responsive while planning:** planners run in the background, the controls lock
  until the run finishes, and errors are shown in the results panel.
- **Light and dark mode** that follows the system setting.

## Running the Project

Requires Python 3.10+. From the project folder:

```powershell
python -m venv .venv
.\.venv\Scripts\activate
pip install -r requirements.txt
```

Start the GUI:

```powershell
python app.py
```

Run the tests:

```powershell
python -m unittest discover -s tests
python -m unittest discover -s tests/unit -v
python -m unittest discover -s tests/integration -v
```

`tests/integration/test_csp_limits.py` checks every major/track/math combination and
takes a long time, so it is skipped unless enabled:

```powershell
$env:RUN_SLOW_TESTS = "1"
python -m unittest tests.integration.test_csp_limits -v
```

## Known Limitations

**Dataset scope**
- The catalogue contains only Computing and Mathematics courses (9 Level 1 courses).
  Without a math field, every major reaches 84 of the 93 required credits because
  there are not enough Level 1 courses. This is a limit of the data, not a fault in the planners.
- Foundation (FOUN) courses have no timetable data, so plans that include them are
  marked "some times TBC" rather than confirmed.

**CSP search budget**
- CSP stops after 20,000 search steps so it cannot run indefinitely. For 19
  combinations (mostly the Statistics math field, plus some Abstract Algebra
  combinations, with Computer Science or Cybersecurity) it reaches this limit and
  returns only 15–36 credits; the GUI shows "Search limit reached, try different
  choices". Greedy finds an 87-credit plan for the same choices, so this is a
  limitation of the search, not the data.
- Some other combinations complete correctly but take noticeably longer (for example
  Computer Science with Abstract Algebra).

**Greedy**
- Greedy never revisits a choice, so it can return a partial plan where CSP
  completes. For example, Computer Science + AI & Data Science + Calculus gives
  87 credits with Greedy and 93 with CSP.

**GUI options**
- Software Engineering requires departmental approval for `COMP3911`, and the GUI has
  no approval option, so Software Engineering plans are always partial.
- The GUI always plans three years without summer terms, and allows courses whose
  times are not yet known; the planner supports these options but the GUI does not
  expose them.

## Future Improvements

- CSP: better search ordering, a larger or adaptive budget, or starting the search
  from the Greedy plan.
- GUI: fall back to the Greedy plan when CSP reaches its search limit.
- Data: add courses from other faculties so plans without a math field can complete.

## AI Usage Statement

Claude served as a reviewer and advisor during development of the interface, the CSP planner and the greedy algorithm, as well as for automated testing and documentation.

Some code and data files, including constraint definitions, track data and the colour theme, were generated, then reviewed and checked before use. Claude also ran the planners across all 312 combinations to inform sections of the documentation, and produced early UI mockups and the outline for the report.

All design decisions were made by the team. Each suggestion was applied or rejected during review, and every reported result comes from running the actual code.
