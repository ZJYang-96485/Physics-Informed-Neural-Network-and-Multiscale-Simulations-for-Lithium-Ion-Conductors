"""Independent checks on published 24K-B0 summaries. No private data or packages required."""
import csv
import gzip
import hashlib
import json
from pathlib import Path
from statistics import mean

ROOT = Path(__file__).resolve().parent
R = ROOT / "results"


def require(condition, message):
    if not condition:
        raise ValueError(message)


def table(name):
    with (R / (name + ".csv")).open(encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


def paired(name, filters, method, column, keys):
    rows = [r for r in table(name) if all(r[k] == v for k, v in filters.items())]
    cols = {}
    for key in keys:
        group = [r for r in rows if r[method] == key]
        col = {r["parent"]: float(r[column]) for r in group}
        require(len(group) == 12 and set(col) == {f"D{i}" for i in range(45, 57)}, key)
        cols[key] = [col[p] for p in sorted(col)]
    return cols


def check():
    with (ROOT / "Review_manifest.csv").open(encoding="utf-8", newline="") as f:
        files = list(csv.DictReader(f))
    for row in files:
        path = (ROOT / row["path"]).resolve()
        require(path.is_relative_to(ROOT), row["path"])
        require(path.stat().st_size == int(row["bytes"]), str(path))
        require(hashlib.sha256(path.read_bytes()).hexdigest() == row["sha256"], str(path))
    print(f"{len(files)} file hashes verified")
    require(len(table("state_inventory")) == 68, "State count")
    tests = table("verification")
    require(len(tests) == 42 and all(float(t["maximum"]) <= float(t["limit"]) for t in tests), "Tests")
    cross = table("crosschecks")
    require(len(cross) == 33 and max(abs(float(t["got"]) - float(t["expected"])) for t in cross) < 1.2e-10, "Reference checks")
    with gzip.open(R / "registered_budget.csv.gz", "rt", encoding="utf-8", newline="") as f:
        records = list(csv.DictReader(f))
    require(len(records) == 3456, "Registered rows")
    for row in records:
        ref, e, a = [float(row[k]) for k in ("ref_rms", "abs_rms", "allow")]
        require(abs(a - sum(float(row[k]) for k in ("mesh", "step", "floor"))) < 1e-8, "Allowance")
        room = .1 * ref - 1.1 * a
        require(abs(room - float(row["room"])) < 1e-8, "Remaining error budget")
        require((row["passes"] == "True") == (row["eligible"] == "True" and room > e), "Decision")
    flagged = table("three_cases")
    for key in ["D48F", "D51F", "D56R"]:
        values = {r["n"]: r for r in flagged if r["case"] == key}
        require(float(values["128"]["room"]) <= 0 < float(values["160"]["room"]), key)
        r = values["160"]
        bound = (float(r["abs_rms"]) + float(r["allow"])) / (float(r["ref_rms"]) - float(r["allow"]))
        require(abs(bound - float(r["r_plus"])) < 1e-9 and bound > .10, key)
        print(f"{key} conservative near-slot error at 160³ = {bound:.2%}")
    fields = paired("cut_parent", dict(n="160", region="all", effect="H"), "model", "relative", ["constant", "residual"])
    gains = [a - b for a, b in zip(fields["constant"], fields["residual"])]
    require(min(gains) > 0 and abs(mean(gains) - .047404) < .000001, "Parent gain")
    print(f"Cut error {mean(fields['constant']):.2%} to {mean(fields['residual']):.2%} across {len(gains)} parents")
    tile = paired("patch_parent", dict(n="160", region="all", family="tile"), "method", "relative", ["constant", "source"])
    require(abs(mean(tile["source"]) - .118369) < .000001, "Interior error")
    print(f"Interior tile error {mean(tile['constant']):.2%} to {mean(tile['source']):.2%}")
    for row in table("constraints"):
        require(0 <= float(row["domain_min"]) <= float(row["domain_max"]) <= 1, "Occupancy")
        require(max(float(row[k]) for k in ("balance_max", "inventory_max")) < 1e-10, "Balance")
    hot = paired("hotspot_parent", dict(region="gb", pct="10"), "method", "overlap", ["gradient", "fit", "weighted"])
    require(all(a > b for a, b in zip(hot["gradient"], hot["fit"])), "Top decile")
    print("Top-decile overlap", {k: f"{mean(v):.1%}" for k, v in hot.items()})
    dense, slab = [json.loads((R / f"{k}_memory.json").read_text(encoding="utf-8")) for k in ("dense", "slab")]
    require(len(dense["errors"]) == len(slab["errors"]) == 4, "Grid count")
    require(max(abs(a - b) for a, b in zip(dense["errors"], slab["errors"])) < 1e-10, "Streaming")
    print("Published checks passed")


if __name__ == "__main__":
    check()
