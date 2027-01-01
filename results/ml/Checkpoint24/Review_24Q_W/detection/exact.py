"""Exact pure-step sensitivity. No model fitting, random draws or change to study.py."""
import csv
import io
import itertools
import os
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
TARGET = HERE / "exact.csv"
BASE = 4_000_000                 # microvolts
CLEAN_RADIUS = 1e-6             # clean null floor in scorer.radius
PAIR_SWAP = (1, 0, 3, 2)
ASSIGNMENTS = tuple(itertools.permutations(range(4)))

def contrast(rise):
    fb, rb, fs, rs = rise
    return abs(fb - rb) - abs(fs - rs)

def levels():
    # delta B, delta S. Common rise is arbitrary in this unquantized check.
    yield "zero", (0, 0, 0, 0)
    for name, b, s in (("common",0,0), ("equal150",150,150), ("opposite150",150,-150),
                       ("equal300",300,300), ("opposite300",300,-300),
                       ("shrink150",150,0), ("grow150",0,150)):
        yield name, tuple(10_000 + d // 2 for d in (b, -b, s, -s))

def observe(rise, first, design, moving):
    # Arm order FB, RB, FS, RS. Assignment maps each arm to a physical channel.
    second = first if design == "fixed" else tuple(first[i] for i in PAIR_SWAP)
    total = [0]*4
    for channels, affected in ((first,0), (second,int(moving))):
        for i, channel in enumerate(channels):
            step = 300 if channel == affected else 0
            pre = BASE
            loaded = BASE + rise[i] + step
            ref_before = BASE
            ref_after = BASE + step
            total[i] += loaded - pre
            if design == "balanced_ref":
                total[i] -= ref_after - ref_before
    assert all(v % 2 == 0 for v in total)
    return contrast([v // 2 for v in total])

def rows():
    assert len(ASSIGNMENTS) == 24
    for moving in (False, True):
        for design in ("fixed", "balanced", "balanced_ref"):
            for name, rise in levels():
                truth = contrast(rise)
                values = [observe(rise, p, design, moving) for p in ASSIGNMENTS]
                positive = sum(v > CLEAN_RADIUS for v in values)
                negative = sum(v < -CLEAN_RADIUS for v in values)
                none = len(values) - positive - negative
                if design == "balanced_ref" or (design == "balanced" and not moving):
                    assert values == [truth]*24
                if name in ("zero", "common") and design != "balanced_ref":
                    assert (positive, negative, none) == {
                        ("fixed",False):(12,12,0), ("balanced",False):(0,0,24),
                        ("fixed",True):(0,0,24), ("balanced",True):(4,4,16)
                    }[design,moving]
                yield dict(step="moving" if moving else "stationary", design=design, case=name,
                           delta_B_uV=rise[0]-rise[1], delta_S_uV=rise[2]-rise[3], truth_uV=truth,
                           n=24, shrink=positive, grow=negative, abstain=none,
                           false_calls=positive+negative if truth==0 else "",
                           correct=(positive if truth>0 else negative) if truth else "",
                           wrong=(negative if truth>0 else positive) if truth else "",
                           min_uV=min(values), max_uV=max(values), mean_uV=sum(values)/len(values))

def main():
    if not __debug__:
        raise RuntimeError("Use ordinary Python with assertions enabled")
    records = list(rows())
    assert len(records) == 48
    buf = io.StringIO(newline="")
    w = csv.DictWriter(buf, list(records[0]), lineterminator="\n")
    w.writeheader()
    w.writerows(records)
    if sys.argv[1:] == ["--record"]:
        # Initial export only under the existing resource coordinator.
        sys.path.insert(0, os.environ["Q24_ROOT"])
        import manage
        manage.put(TARGET, buf.getvalue())
    elif sys.argv[1:]:
        raise SystemExit("Usage: python -B detection/exact.py")
    assert TARGET.read_text(encoding="utf-8") == buf.getvalue()
    print("Pure-step audit passed, 48 conditions x 24 assignments.")
if __name__ == "__main__":
    main()
