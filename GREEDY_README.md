# Greedy Algorithm and Benchmark

## 1. `greedy_algo.py` - Greedy Baseline Algorithm

Generates a degree plan using a greedy approach as a baseline for comparison with the CSP solver. It makes immediate scheduling decisions without backtracking.

* The algorithm visits semesters chronologically and checks each unscheduled candidate for availability, prerequisites, timetable clashes, foundation restrictions and credit limits.<br>
* Eligible courses are permanently added to the semester. Courses completed in that semester become available as prerequisites for subsequent semesters. No previous assignments are undone.


```bash
python greedy_algo.py --major <major> --track <track> --math-track <math-track>

python greedy_algo.py --major computer_science --track ai_data

python greedy_algo.py --major cybersecurity --track database --math-track statistics
```


## 2. `benchmark.py` - Algorithm Comparison

Compares the performance and completeness of the CSP and greedy algorithms under identical planning inputs.
* Each algorithm runs three times by default.
* The script collects execution time, courses scheduled, credits, shortfall, completion, verification, search choices and backtracks from each returned result dictionary.
* `csv.DictWriter` exports every individual run to `benchmark_results.csv`. `benchmark()` returns a list of dictionaries containing the recorded metrics.


```bash
python benchmark.py --output <file_name>

python benchmark.py

python benchmark.py --output results.csv
```