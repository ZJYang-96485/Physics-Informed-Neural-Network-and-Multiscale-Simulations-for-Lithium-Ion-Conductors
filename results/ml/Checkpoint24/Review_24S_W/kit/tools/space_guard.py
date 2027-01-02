"""24S Windows disk admission check. Read-only snapshots. Run with python -B."""
import argparse
import json
import os
from pathlib import PureWindowsPath
import re
import shutil
import stat
import sys

MIB = 1024**2
MARGIN = 128
# Total, reserved for final replay and delivery, both in MiB.
MODES = {"compact": (256, 64)}
RESERVES = {"C": 12288, "D": 162560}


def require(ok, message):
    if not ok:
        raise ValueError(message)


def path_spec(raw, allow_drive):
    p = PureWindowsPath(raw)
    require(p.is_absolute() and re.fullmatch("[a-zA-Z]:", p.drive),
            "Use an absolute local drive-letter path")
    drive = p.drive[0].upper()
    require(drive == "D",
            "24S uses D only")
    require(re.fullmatch(r"S24_[A-Za-z0-9_-]{1,64}", p.name),
            "Use a dedicated new S24_ run name, e.g. S24_20270102T220000Z")
    for part in p.parts[1:]:
        require(not re.search(r'[<>:"|?*\x00-\x1f]|[. ]$', part)
                and not re.fullmatch(r"(?i)(con|prn|aux|nul|com[1-9]|lpt[1-9])(\..*)?", part),
                "Invalid or ambiguous Windows path component")
    return p, drive


def inspect_entry(s):
    require(not (s.st_file_attributes & stat.FILE_ATTRIBUTE_REPARSE_POINT),
            "Reparse point in scratch path or run tree")
    require(stat.S_ISDIR(s.st_mode) or stat.S_ISREG(s.st_mode),
            "Unexpected entry type in scratch tree")


def tree_mib(root, check):
    # Check components in order. Never resolve a link or enumerate a parent.
    for p in reversed(root.parents):
        s = os.lstat(p)
        inspect_entry(s)
        require(stat.S_ISDIR(s.st_mode), "Scratch parent must exist and be a directory")
    try:
        s = os.lstat(root)
    except FileNotFoundError:
        require(not check, "Run directory missing, verify the volume and path")
        return 0
    inspect_entry(s)
    require(check and stat.S_ISDIR(s.st_mode),
            "Expected a fresh run path, or --check for an existing run directory")
    # Charge at least one 4 KiB unit per entry. Check actual free space separately.
    used = 4096
    stack = [str(root)]
    while stack:
        with os.scandir(stack.pop()) as entries:
            for entry in entries:
                s = entry.stat(follow_symlinks=False)
                inspect_entry(s)
                if stat.S_ISDIR(s.st_mode):
                    stack.append(entry.path)
                used += max(1, (s.st_size + 4095) // 4096) * 4096
                require(used <= MODES["compact"][0] * MIB, "Run exceeds 256 MiB")
    return (used + MIB - 1) // MIB


def free_mib(drive):
    import ctypes
    root = drive + ":\\"
    require(ctypes.windll.kernel32.GetDriveTypeW(ctypes.c_wchar_p(root)) in (2, 3),
            "Missing or unsupported local volume " + drive)
    return shutil.disk_usage(root).free // MIB


def assess(free, drive, used, check, mode, pending, finish, minima):
    require(not check or mode in MODES, "Pin the original --mode for --check")
    require(not finish or check, "--finish requires --check")
    require((check and pending > 0) or (not check and pending == 0),
            "Only --check takes --pending-mib, a required positive integer")
    floors = {d: max(RESERVES.get(d, 3072), minima.get(d, 0))
              for d in sorted({"C", "D", drive})}
    head = {d: free[d] - floors[d] - MARGIN for d in floors}
    info = dict(status="HOLD", free_MiB=free, floor_MiB=floors,
                margin_MiB=MARGIN, run_MiB=used, target=drive)
    deficits = {d: -v for d, v in head.items() if v < 0}
    if deficits:
        info["below_floor_plus_margin_MiB"] = deficits
    for candidate in ([mode] if mode else MODES):
        total, final = MODES[candidate]
        holdback = 0 if finish else final
        remaining = min(total - used, head[drive]) - holdback
        required = pending + holdback if check else total
        if not deficits and head[drive] >= required and remaining >= pending:
            return dict(info, status="OK", mode=candidate, cap_MiB=total,
                        protected_finish_MiB=holdback, available_for_phase_MiB=remaining)
    shortfall = {d: max(0, (required if d == drive else 0) - v) for d, v in head.items()}
    return dict(info, additional_free_MiB=shortfall, mode_checked=candidate,
                over_phase_budget_MiB=max(0, used + required - total))


def self_test():
    def run(d=185000, c=14500, used=0, check=False, mode=None, pending=0,
            finish=False, extra=None, minima=None):
        free = {"C": c, "D": d}
        if extra is not None:
            free["E"] = extra
        return assess(free, "D" if extra is None else "E", used, check,
                      mode, pending, finish, minima or {})

    def expect(ok):
        require(ok, "Self-test failed")

    expect(run()["mode"] == "compact")
    expect(run(c=10919,d=187521)["additional_free_MiB"]=={"C":1497,"D":0})
    expect(run(c=15656,d=185497)["status"]=="OK")
    expect(resources(1,25,100)["resource_ok"])
    for ac,mem in [(1,24),(0,80),(255,55)]:
        expect(not resources(ac,mem,100)["resource_ok"])
    expect(run(c=3051, d=3440)["status"] == "HOLD")
    expect(run(c=3051,d=3440,mode="compact")["additional_free_MiB"] == {"C":9365,"D":159504})
    expect(run(c=12415, d=180000)["status"] == "HOLD")
    expect(run(c=99999, d=162943)["status"] == "HOLD")
    expect(run(c=12416, d=162944)["mode"] == "compact")
    expect(run(d=163712)["mode"] == "compact")
    expect(run(extra=3455)["status"] == "HOLD")
    expect(run(extra=3456)["mode"] == "compact")
    expect(run(c=14500, minima={"C": 14500})["status"] == "HOLD")
    for used, finish, ok in [(184, False, True), (185, False, False),
                             (248, True, True), (249, True, False)]:
        expect((run(used=used, mode="compact", check=True, pending=8,
                    finish=finish)["status"] == "OK") == ok)
    expect(run(d=162759, check=True, mode="compact", pending=8)["status"] == "HOLD")
    expect(path_spec(r"D:\S24_abc", "")[1] == "D")
    expect(path_spec(r"D:\My research\储存\S24_new", "")[1] == "D")
    for bad in [r"C:\S24_bad", "C:/", r"D:S24_bad", r"E:\S24_bad", r"D:\x\..\S24_bad",
                r"\\host\share\S24_bad", r"C:\old", r"D:\S24_bad:stream"]:
        try:
            path_spec(bad, "")
        except ValueError:
            continue
        raise ValueError("Unsafe path accepted")
    return {"status": "SELF_TEST_OK", "scope": "Synthetic policy and path checks only"}


def resources(ac, available, total):
    require(total > 0 and 0 <= available <= total, "Invalid memory data")
    return dict(ac_online=(ac == 1), available_RAM_pct=round(100*available/total, 3),
                resource_ok=(ac == 1 and 4*available >= total))

def system_snapshot():
    import ctypes as c
    from ctypes import wintypes as w
    class Power(c.Structure):
        _fields_=[(n,c.c_ubyte) for n in ("AC","flag","battery","status")]+[
            ("life",w.DWORD),("full",w.DWORD)]
    class Memory(c.Structure):
        _fields_=[("length",w.DWORD),("load",w.DWORD)]+[
            (n,c.c_uint64) for n in ("total","avail","pf","pfa","vm","vma","extended")]
    k=c.WinDLL("kernel32",use_last_error=True)
    power=Power()
    mem=Memory()
    mem.length=c.sizeof(mem)
    require(k.GetSystemPowerStatus(c.byref(power)) and k.GlobalMemoryStatusEx(c.byref(mem)),
            "AC or RAM unavailable")
    import hashlib
    labels=[]
    for letter in ("C","D"):
        # Keep local drive identities out of the review report.
        root=c.c_wchar_p(letter+":\\")
        require(k.GetDriveTypeW(root)==3,"Use fixed local C and D")
        name=c.create_unicode_buffer(128)
        require(k.GetVolumeNameForVolumeMountPointW(root,name,len(name)),
                "Cannot identify local volume "+letter)
        labels.append(name.value)
    require(labels[0]!=labels[1],"Unexpected duplicate volumes")
    return dict(volume_token=hashlib.sha256("|".join(labels).encode()).hexdigest()[:24],
                **resources(power.AC,mem.avail,mem.total))

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--self-test", action="store_true")
    group.add_argument("--run", help="Absolute dedicated S24_ directory")
    parser.add_argument("--token", default="", help="Volume token from live admission, required for --check")
    parser.add_argument("--mode", choices=MODES)
    parser.add_argument("--check", action="store_true", help="Recheck existing run")
    parser.add_argument("--pending-mib", type=int, default=0, help="All pending concurrent writes")
    parser.add_argument("--finish", action="store_true", help="Release protected replay budget")
    for name in ("c", "d", "other"):
        parser.add_argument("--min-" + name + "-mib", type=int, default=0)
    a = parser.parse_args()
    try:
        if a.self_test:
            result = self_test()
        else:
            require(os.name == "nt", "Live checks require the Windows laptop")
            path, drive = path_spec(a.run, "")
            minima = {"C": a.min_c_mib, "D": a.min_d_mib}
            if drive not in minima:
                minima[drive] = a.min_other_mib
            free = {d: free_mib(d) for d in sorted(minima)}
            used = tree_mib(path, a.check)
            result = assess(free, drive, used, a.check, a.mode, a.pending_mib,
                            a.finish, minima)
            snap = system_snapshot()
            result.update(snap)
            if not snap['resource_ok']:
                result.update(status="HOLD", reason="Requires confirmed AC and >=25% available physical RAM")
            if (a.check or a.token) and snap['volume_token'] != a.token:
                result.update(status="HOLD", reason="Missing or changed volume identity")
    except (ValueError, OSError, KeyError, AttributeError) as exc:
        result = {"status": "HOLD", "reason": str(exc)}
    print(json.dumps(result, ensure_ascii=True, sort_keys=True))
    return 2 if result["status"] == "HOLD" else 0


if __name__ == "__main__":
    sys.exit(main())
