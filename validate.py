"""Runs the three validation cases and records what actually happened."""
import csv
from process_map import ROOT, FIELDS, load, check

tests = ROOT / "data" / "test-cases"
ev = ROOT / "output" / "evidence"
tests.mkdir(exist_ok=True)
ev.mkdir(parents=True, exist_ok=True)
# SYNTHETIC test inputs: id, name, row, expected issues
CASES = [
    ("T01", "Normal input", ["TEST-1", "processing", "5", "Team B", "none"], []),
    ("T02", "Missing or empty input", ["TEST-2", "processing", "", "Team C", "none"], ["missing elapsed_hours"]),
    ("T03", "Constraint violation", ["TEST-3", "shipped", "-4", "Team C", "none"], ["elapsed_hours must be a number >= 0"]),
]
results = []
for tid, name, row, expected in CASES:
    path = tests / f"{tid}.csv"
    with path.open("w", newline="") as f:
        csv.writer(f).writerows([FIELDS, row])
    observed = [i[2] for i in check(load(path))]
    status = "PASS" if observed == expected else "FAIL"
    show = lambda x: "; ".join(x) or "no issues"
    (ev / f"{tid}.log").write_text(f"input: {row}\nexpected: {show(expected)}\nobserved: {show(observed)}\nresult: {status}\n")
    results.append([tid, name, show(expected), show(observed), status, f"output/evidence/{tid}.log"])
    print(tid, status, "-", show(observed))
with open(ROOT / "output" / "validation-results.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["test_id", "test_case", "expected", "observed", "pass_fail", "evidence"])
    w.writerows(results)
