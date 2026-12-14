"""Recompute headline 23T comparisons using only the published CSVs and Python 3."""
from collections import defaultdict
from pathlib import Path
from statistics import mean, median
import csv
import math

DATA = Path(__file__).resolve().parent / "data"


def rows(name):
    with (DATA / (name + ".csv")).open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def flag(value):
    if value not in {"True", "False"}:
        raise ValueError(value)
    return value == "True"


def main():
    checks = rows("Verification")
    assert len(checks) == 44 and all(flag(r["passed"]) for r in checks)
    cases = rows("Field_Qualification_Table")
    faces = rows("Trace_Admissibility")
    qualified = {r["case_id"] for r in cases if flag(r["qualified"])}
    strict = {r["case_id"] for r in faces if flag(r["strict"])}
    assert qualified == {r["case_id"] for r in faces if flag(r["cell_pass"])}
    assert strict <= qualified and (len(cases), len(qualified), len(strict)) == (222, 208, 52)
    print("Steady cases, cell-qualified, strict", len(cases), len(qualified), len(strict))
    fine = rows("Focused_Refinement")
    assert len({r["parent"] for r in fine}) == len(fine) == 12
    for label, limit in [("effective_error", 0.05), ("J_L2", 0.10)]:
        values = [float(r[label]) for r in fine]
        print(label, f"median {median(values):.2%}", "below target", sum(v < limit for v in values))
    octants = {r["arrangement"]: float(r["G"]) for r in rows("Isotexture")}
    print("Connected band / transverse barrier", round(octants["bridge"] / octants["stripe"], 2))
    paired = defaultdict(dict)
    for r in rows("Simulation_Manifest"):
        if r["case_id"] in qualified:
            paired[r["parent_geometry_id"]][r["mode"]] = float(r["G"])
    changes = [x["crack"] / x["X"] - 1 for x in paired.values() if "crack" in x]
    assert len(changes) == 6
    print("Mean slit effect", f"{mean(changes):.2%}")
    for r in rows("Transient_Balance"):
        if float(r["dt"]) == .003 and float(r["t"]) == .12:
            print("Mean concentration at reversal", r["mode"], round(float(r["mean"]), 3))
    exact = [r for r in rows("Port_Recovery") if r["method"] == "exact"]
    assert len(exact) == 14 and all(flag(r["passed"]) for r in exact)
    print("Worst exact recovery error", max(float(r["J_L2"]) for r in exact))
    summary = {r["method"]: r for r in rows("Model_Group_Means") if r["split"] == "test"}
    for method, result in summary.items():
        by_parent = defaultdict(list)
        passed = 0
        for r in rows("Model_Comparison_Table"):
            if r["split"] == "test" and r["method"] == method:
                by_parent[r["parent"]].append(float(r["J_L2"]))
                passed += flag(r["pass_joint"])
        estimate = mean(mean(x) for x in by_parent.values())
        assert len(by_parent) == 5 and sum(map(len, by_parent.values())) == 24
        assert math.isclose(estimate, float(result["J_L2"]), abs_tol=1e-9)
        print(method, f"{estimate:.2%}", f"{passed}/24")
    print("Review checks passed.")


if __name__ == "__main__":
    main()
