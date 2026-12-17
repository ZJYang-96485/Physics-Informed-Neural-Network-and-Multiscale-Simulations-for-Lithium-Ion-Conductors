"""Verify the public 24D review using the Python standard library."""
import csv
import hashlib
import re
from pathlib import Path
from statistics import mean

ROOT = Path(__file__).resolve().parent


def check(condition, context):
    if not condition:
        raise ValueError(context)


def rows(path):
    with (ROOT / path).open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def results(name):
    return rows("results/" + name + ".csv")


def verify_files():
    manifest = rows("Review_manifest.csv")
    known = {item["path"] for item in manifest} | {"Review_manifest.csv"}
    check(len(known) == len(manifest) + 1, "Repeated manifest paths")
    for item in manifest:
        path = (ROOT / item["path"]).resolve()
        check(ROOT in path.parents, "Path outside review")
        data = path.read_bytes()
        check(len(data) == int(item["bytes"]), item["path"])
        check(hashlib.sha256(data).hexdigest() == item["sha256"], item["path"])
    links = 0
    for name in sorted(known):
        if not name.endswith(".md"):
            continue
        src = ROOT / name
        for url in re.findall(r"\]\(([^)]+)\)", src.read_text(encoding="utf-8")):
            if url.startswith(("http:", "https:", "#")):
                continue
            rel = (src.parent / url.split("#")[0]).resolve().relative_to(ROOT)
            check(rel.as_posix() in known, name + " -> " + url)
            links += 1
    print(f"Verified {len(manifest)} SHA-256 entries and {links} local links.")


def verify_charge():
    decisions = results("Decision_intervals")
    def pairs(study):
        return {x["p"]: x for x in decisions if x["study"] == study and x["pair"] == "o-i"}
    base, packed, liquid = (pairs(k) for k in ("base", "packed", "liquid"))
    check(len(base) == 8 and base.keys() == packed.keys() == liquid.keys(), "Pairing")
    check(len({p[:-1] for p in base}) == 4, "Independent network count")
    check(all(float(r["dCC"]) > 0 > float(packed[p]["dCC"]) for p, r in base.items()), "Taper reversal")
    check(sum(float(r["dCC_lo"]) > 0 > float(packed[p]["dCC_hi"]) for p, r in base.items()) == 4, "Resolved signs")
    check(all(float(r["saved_lo"]) > 0 and float(r["SOC900"]) < 80 for r in base.values()), "Reference scenarios")
    check([p for p, r in base.items() if float(r["dSOC_lo"]) > 0] == ["D16R"], "SOC bound")
    best = max(base.values(), key=lambda r: float(r["SOC900"]))
    soc = float(best["SOC900"])
    delay = float(best["t80"]) - 900
    gap = (80 - soc) / 100 * 5.153198326
    check(best["p"] == "D16F" and round(soc, 2) == 71.20 and round(delay, 1) == 270.3, "Best case")
    check(abs(gap - float(best["deficit_Ah"])) < 1e-7, "Capacity gap")
    saved = [float(r["saved"]) for r in base.values()]
    check((round(min(saved), 1), round(max(saved), 1)) == (26.5, 56.7), "Savings")
    print(f"D16F {soc:.4f}% by 900 s, {gap:.5f} Ah short, {delay:.2f} extra seconds.")
    selected = {k for k, r in liquid.items() if r["opposite"] == "True"}
    check(selected == {"D13R", "D14R", "D15R"}, "Conditional crossings")
    check(all(liquid[k]["properties"] == "False" for k in selected), "Property support")
    check(all(r["recommendation"] == "withhold" for r in results("Screening_order")), "Recommendation")
    print("Three conditional crossings outside property support. No design recommended.")


def verify_prediction():
    scores = results("MJ1_scores")
    for model, target in [("rate", 11.17), ("particle", 75.50)]:
        held = [r for r in scores if r["stage"] == "unseen_rate" and r["model"] == model]
        check(len(held) == 12 and len({r["cell"] for r in held}) == 4, "MJ1 sample")
        error = mean(abs(float(r["forecast_limit_s"]) - float(r["observed_limit_s"])) for r in held)
        check(round(error, 2) == target, model + " switch time")
        print(f"MJ1 {model} mean absolute switch error {error:.2f} s.")
    for model, expected, false_pass in [("G32", 0.0430, 0), ("ridge", 0.0133, 2)]:
        pred = [r for r in results("Held_predictions") if r["split"] == "test"
                and r["model"] == model and r["texture"] in ("R", "F")]
        screening = [r for r in results("Held_screen") if r["model"] == model and r["t"] in ("R", "F")]
        mae = mean(abs(float(r["pred"]) - float(r["G96"])) for r in pred)
        fp = sum(r["pred_pass"] == "True" and r["resolved_pass"] == "False" for r in screening)
        check(len(pred) == 48 and round(mae, 4) == expected, model + " conductance")
        check(len(screening) == 8 and fp == false_pass, model + " screening")
        print(f"{model} directional MAE {mae:.4f}, {fp} false acceptances.")


def verify_numerics():
    clocks = results("Clock_comparison")
    check(len(clocks) == 232 and all(x["pass_check"] == "True" for x in clocks), "Clocks")
    fields = results("Direct_checks")
    primary = [r for r in fields if r["level"] == "primary" and r["change"] == "mesh"]
    check(len(primary) == 30 and sum(r["local"] == "True" for r in primary) == 24, "Primary mesh")
    def key(r):
        return r["form"], r["z"], r["event"]
    selected = results("Qualified_fields")
    check(len(selected) == 30 and len({key(r) for r in selected}) == 30, "Snapshot count")
    for s in selected:
        tests = [r for r in fields if key(r) == key(s) and r["level"] == s["level"]]
        check({r["change"] for r in tests} == {"mesh", "step"}
              and all(r["local"] == "True" for r in tests), s["name"])
    print("232 clock comparisons passed. Mesh checks passed for 24/30 initially and 30/30 after refinement.")


if __name__ == "__main__":
    verify_files()
    verify_charge()
    verify_prediction()
    verify_numerics()
