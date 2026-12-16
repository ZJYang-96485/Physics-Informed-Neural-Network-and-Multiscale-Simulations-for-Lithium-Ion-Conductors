"""Verify the published review and independently recompute its primary comparisons."""
import csv
import hashlib
from pathlib import Path
from statistics import mean

root = Path(__file__).resolve().parent


def rows(filename):
    with (root / filename).open(encoding="utf-8-sig", newline="") as handle:
        return list(csv.DictReader(handle))


def check(condition, message):
    if not condition:
        raise ValueError(message)


manifest = rows("Review_manifest.csv")
for item in manifest:
    path = root / item["file"]
    check(path.resolve().is_relative_to(root), "Invalid manifest path")
    data = path.read_bytes()
    check(len(data) == int(item["bytes"]), str(path))
    check(hashlib.sha256(data).hexdigest() == item["sha256"], str(path))
print(f"Verified {len(manifest)} files against the review manifest.")

scores = rows("Integrated/results/Extra_scores.csv")
summary = rows("Integrated/results/Extra_summary.csv")
for group in summary:
    subset = [s for s in scores if (s["model"], s["interval"]) ==
              (group["model"], group["interval"])]
    check(len(subset) == len({s["cell"] for s in subset}) == int(group["n"]) == 32,
          "Unexpected cohort size")
    mae = mean(float(s["MAE"]) for s in subset)
    check(abs(mae - float(group["mae"])) < 1e-7, group["model"])
    if group["interval"] == "full":
        print(f"32-cell mean absolute error for {group['model']} = {mae:.2f} mV")

ref = next(r for r in rows("Electrochemistry/results/Rate_cases.csv") if r["id"] == "F11")
soc = 100 * (float(ref["s0"]) + float(ref["Ah900"]) / float(ref["window_Ah"]))
check(abs(soc - float(ref["SOC900_pct"])) < 1e-6, "F11 charge balance")
print(f"Reference state of charge at 900 s = {soc:.2f}%")

pairs = rows("Electrochemistry/results/Particle_pairs.csv")
primary = [r for r in pairs if r["name"] == "narrow_full"]
check(len({r["parent"] for r in primary}) == 6, "Particle count")
check({r["parent"] for r in primary if r["screen"] != "pass"} == {"P07"},
      "Particle exclusions")
margins = rows("Integrated/results/Final_margins.csv")
check(all(r["project_pass"] == "False" for r in margins), "Project decisions")
check([(r["test"], r["parent"]) for r in margins if r["opposite_classes"] == "True"]
      == [("hypothetical", "P13")], "Numerical separation")
for parent in ("P13", "P14"):
    r = next(r for r in margins if r["parent"] == parent and r["test"] == "baseline")
    gain = float(r["t80_intact"]) - float(r["t80_open"])
    check(abs(gain - float(r["time_gain"])) < 1e-6, parent)
    check(float(r["t80_open"]) > 900 and float(r["time_gain_lower"]) > 0
          and float(r["delta_lower"]) < 0, parent)
    print(f"{parent} reached 80% {gain:.2f} s earlier with an open slot, after 900 s.")
