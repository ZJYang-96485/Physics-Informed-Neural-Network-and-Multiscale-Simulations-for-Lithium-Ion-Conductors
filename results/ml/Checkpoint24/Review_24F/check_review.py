"""Verify the public 24F review and recompute selected scientific results. Standard library only."""
from pathlib import Path
import csv
import hashlib
import json
import re
from statistics import mean
from urllib.parse import unquote

root = Path(__file__).resolve().parent

def check(ok, message):
    if not ok:
        raise ValueError(message)

def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()

def rows(name):
    with (root / name).open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))

def data(key):
    return rows("results/" + key + ".csv")

def read(p):
    return json.loads(p.read_text(encoding="utf8"))

manifest = rows("Review_manifest.csv")
check(len({r["file"] for r in manifest}) == len(manifest), "duplicate paths")
for entry in manifest:
    p = (root / entry["file"]).resolve()
    check(p.is_relative_to(root) and p.stat().st_size == int(entry["bytes"]), p)
    check(digest(p) == entry["sha256"], p)
    if p.suffix in (".md", ".ipynb"):
        body = p.read_text(encoding="utf8")
        if p.suffix == ".ipynb":
            body = "\n".join("".join(c["source"]) for c in read(p)["cells"] if c["cell_type"] == "markdown")
        for target in re.findall(r"\]\((?!https?://)([a-zA-Z0-9_./%#-]+)\)", body):
            link = (p.parent / unquote(target.split("#")[0])).resolve()
            check(link.is_relative_to(root) and link.exists(), (p.name, target))
for p in (root / "protocol").glob("*.json"):
    check(digest(p) == p.with_suffix(".sha256").read_text().strip(), p)
    for filename, h in read(p).get("forecasts", {}).items():
        check(digest(root / "results" / filename) == h, filename)
figs = data("Figures")
check(len(figs) == 16, "expected 16 figures")
for fig in figs:
    p = root / "figures" / (fig["name"] + ".pdf")
    check(digest(p) == fig["sha"] and float(fig["dpi"]) >= 300, p)
    check(all(p.with_suffix(s).is_file() for s in [".png", ".svg"]), p)
print(len(manifest), "file hashes, links, forecast locks and 16 figure sets verified.")

a = read(root / "results/Accounting.json")
ah = 10 * 900 / 3600
check(len(data("All_57")) == 57, "control count")
check(abs(a["SOC"] - (10 + 100 * ah / a["capacity"])) < 1e-7, "SOC")
check(abs(a["short"] - (0.70 * a["capacity"] - ah)) < 1e-7, "charge balance")
print(f"Reference at 900 s: {a['SOC']:.5f}% SOC, {a['short']:.6f} Ah short.")
for model, t, q in [("rate", 16.25, 25.83), ("particle", 85.75, 85.53)]:
    cells = [v for v in data("Cell_errors") if v["study"] == "Kim" and float(v["rate"]) == 3 and v["model"] == model]
    check(len(cells) == 4 and {v["cell"] for v in cells} == set("5678"), "cell IDs")
    for k, ref in [("abs_s", t), ("abs_mAh", q)]:
        check(abs(mean(float(v[k]) for v in cells) - ref) < 0.005, model + k)
    print(f"Kim 3C, {model}: {t} s switch MAE, {q} mAh charge MAE.")

def key(r):
    return tuple(r[k] for k in ("parent", "form", "depth", "event"))

def passes(r):
    return (max(float(r[k]) for k in ("c", "J", "Jx_rel", "Jy_rel", "Jz_rel", "hot_motion")) < 0.1
            and min(float(r[k]) for k in ("hot", "cold")) >= 0.5
            and min(float(r[k]) for k in ("Jx_reference", "Jy_reference", "Jz_reference")) > 0.063104)

def gate(records):
    checks = {}
    for r in records:
        pair = checks.setdefault(key(r), {})
        check(r["change"] not in pair, "duplicate comparison")
        pair[r["change"]] = passes(r)
    check(all(set(v) == {"step", "mesh"} for v in checks.values()), "missing mesh or time test")
    return {k: all(v.values()) for k, v in checks.items()}

first = gate(data("Wave_checks"))
after = gate([r for r in data("Further_checks") if r["parent"] != "D17F"] + data("Repeat_checks"))
check(len(first) == 180 and sum(first.values()) == 171, "first test")
check({k for k, v in first.items() if not v} == set(after) and all(after.values()), "retests")
status = data("Wave_status")
check(len(status) == len(first) and set(map(key, status)) == set(first), "unique observations")
for v in status:
    check(first[key(v)] == (v["first_gate"] == "True") and v["passing"] == "True", key(v))
print("171/180 passed initially, 9/9 passed the finer tests. Two simulated networks.")

fields = data("Secondary_fields")
for event, coarse, ridge in [("early", 0.1405, 0.0826), ("equal", 0.1397, 0.3444), ("deadline", 0.1548, 5.1587)]:
    for model, target in [("coarse", coarse), ("ridge", ridge)]:
        means = []
        for parent in ("D19", "D20"):
            r = [v for v in fields if v["event"] == event and v["model"] == model and v["parent"] == parent and v["final_ok"] == "True"]
            check(len(r) == 18, "matched controls")
            means.append(mean(abs(float(v["estimate"]) - float(v["truth"])) for v in r))
        check(abs(mean(means) - target) < 0.00005, (event, model))
    print(f"{event} RMS flux MAE, coarse {coarse:.4f}, ridge {ridge:.4f} umol/(m2 s).")
print("All 24F public review checks passed.")
