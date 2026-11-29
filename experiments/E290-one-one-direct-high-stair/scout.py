#!/usr/bin/env python3
"""Check a direct running jump from the last 1-1 pipe to the high stair."""

import argparse
import csv
from hashlib import file_digest
from itertools import groupby, product
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory


ROOT = Path(__file__).resolve().parents[2]
LOCAL = ROOT / "local/experiments"
OUT = LOCAL / "E290"
PARENT = ROOT / "experiments/E090-one-one-surface-lead/candidates/faster-surface-start.fm2"
PARENT_TRACE = LOCAL / "E090/fceux-surface-001/trace.csv"
FIRST, STAIR, GOAL, END = 1174, 1211, 1278, 1293
NEUTRAL, A_ONLY, RUN, RUN_JUMP = "........", ".......A", "R.....B.", "R.....BA"


def sha(path):
    with path.open("rb") as stream:
        return file_digest(stream, "sha256").hexdigest()


def rows(path):
    with path.open(newline="") as stream:
        yield from csv.DictReader(stream)


def reference():
    receipt = json.loads((PARENT_TRACE.parent / "validation.json").read_text())
    assert receipt["status"] == "complete" and receipt["hashes"]["movie"] == sha(PARENT)
    assert sha(PARENT_TRACE) == receipt["trace_sha256"]
    trace = {int(r["frame"]): r for r in rows(PARENT_TRACE) if FIRST <= int(r["frame"]) <= STAIR}
    assert set(trace) == set(range(FIRST, STAIR + 1))
    root = trace[FIRST]
    assert tuple(int(root[key]) for key in ("x_page", "x", "x_sub", "y", "state", "x_speed", "x_absolute")) == (
        11, 73, 16, 144, 0, 40, 40)
    return trace


def jump(frame, hold, last, running):
    return [dict(frame=frame, length=hold, buttons=RUN_JUMP if running else A_ONLY),
            dict(frame=frame + hold, length=last - frame - hold + 1, buttons=RUN if running else NEUTRAL)]


def config(first, last, trials):
    support = dict(id="first-high-support", kind="diagnostic", start_frame=first + 1, end_frame=last,
                   when={"0x000e": 8, "0x001d": 0, "0x00ce": {"min": 48, "max": 80}})
    return dict(schema_version=2, branch_frame=first, end_frame=last, trials=trials, milestones=[support],
                references={}, continuations=[], trace_windows=[dict(start_frame=first, end_frame=last)],
                limits=dict(max_episodes=len(trials)+1, max_emulated_frames=first+(len(trials)+2)*(last-first)))


def pilot_config():
    trials = [dict(id=f"j{frame}-{hold}-{label}", edits=jump(frame, hold, STAIR, running))
              for frame, hold, (label, running) in product((1175, 1176), (28, 30, 32, 34),
                                                           (("coast", False), ("run", True)))]
    assert len(trials) == 16
    return config(FIRST, STAIR, trials)


def carry_config():
    trials = []
    for frame, hold in product(range(1212, 1217), (1, 3, 5, 8, 11, 14, 18, 24, 30)):
        edits = jump(frame, hold, GOAL, True)
        if frame > STAIR + 1:
            edits.insert(0, dict(frame=STAIR+1, length=frame-STAIR-1, buttons=RUN))
        trials.append(dict(id=f"j{frame}-{hold}", edits=edits))
    assert len(trials) == 45
    return config(STAIR, END, trials)


def pose(frame, b):
    return dict(frame=frame, x=256*b[0x6D]+b[0x86]+b[0x400]/256, y=b[0xCE],
                speed=(b[0x57]+128)%256-128, cache=b[0x700], state=b[0x1D], engine=b[0x0E],
                force=b[0x705], facing=b[0x33], moving=b[0x45], y_force=b[0x433],
                y_fraction=b[0x416], y_speed=(b[0x9F]+128)%256-128, sides=b[0x490],
                last_a=bool(b[0x0D]&128), pad=b[0x6FC])


def read_run(folder, definition, parent):
    receipt = json.loads((folder / "run.json").read_text())
    trace = folder / "trace.csv"
    assert receipt["status"] == "complete" and receipt["config"] == definition
    assert receipt["hashes_sha256"]["movie"] == sha(parent)
    assert receipt["outputs_sha256"][trace.name] == sha(trace)
    names = ["baseline", *(trial["id"] for trial in definition["trials"])]
    result = {}
    for (name, group), expected in zip(groupby(rows(trace), key=lambda r: r["episode_id"]), names, strict=True):
        assert name == expected
        result[name] = {int(r["frame"]): bytes.fromhex(r["ram_hex"]) for r in group}
        assert list(result[name]) == list(range(definition["branch_frame"], definition["end_frame"] + 1))
    return result, receipt


def pilot_report(archive):
    data, receipt = read_run(OUT / "pilot", pilot_config(), PARENT)
    for frame, row in archive.items():
        observed = pose(frame, data["baseline"][frame])
        assert observed["x"] == 256*int(row["x_page"])+int(row["x"])+int(row["x_sub"])/256
        for a, b in (("y", "y"), ("engine", "engine"), ("state", "state"), ("facing", "facing"), ("cache", "x_absolute")):
            assert observed[a] == int(row[b])
    roots = []
    supports = []
    for name, raw in data.items():
        if name == "baseline":
            continue
        first = next((pose(f, r) for f, r in raw.items() if f >= 1190 and r[0x1D] == 0 and r[0xCE] < 144), None)
        support = pose(STAIR, raw[STAIR])
        supports.append(dict(trial=name, first=first, final=support))
        if (support["y"], support["state"], support["speed"], support["cache"], support["last_a"]) == (64, 0, 40, 40, False):
            roots.append(dict(trial=name, pose=support))
    roots.sort(key=lambda row: (-row["pose"]["x"], row["trial"]))
    selected = {}
    for row in roots:
        key = tuple(value for field, value in row["pose"].items() if field != "pad")
        selected.setdefault(key, row)
    return dict(definition_commit=receipt["source"]["commit"], counters=receipt["counters"],
                supports=supports, qualifying=len(roots), selected=list(selected.values())[:2])


def carry_report(root):
    trial = root["trial"]
    parent = OUT / "pilot/candidates" / (trial + ".fm2")
    data, receipt = read_run(OUT / trial, carry_config(), parent)
    report = []
    for name, raw in data.items():
        if name == "baseline":
            continue
        poses = [pose(f, ram) for f, ram in raw.items()]
        assert all(poses[0][key] == value for key, value in root["pose"].items())
        launch = next((p for p in poses if p["frame"] <= 1216 and p["state"] == 1 and p["y_speed"] < 0), None)
        upper = next((p for p in poses if p["y"] == 48 and p["state"] == 0), None)
        flag = next((p for p in poses if p["engine"] == 5), None)
        report.append(dict(trial=name, launch=launch, upper=upper, approach=poses[GOAL-STAIR], flag=flag))
    leaders = sorted((row for row in report if row["approach"]["x"] >= 3148.5),
                     key=lambda row: (-row["approach"]["x"], row["approach"]["y"], row["trial"]))
    return dict(root=trial, counters=receipt["counters"],
                earliest_upper=min((row for row in report if row["upper"]),
                                   key=lambda row: row["upper"]["frame"], default=None),
                approaches=leaders, direct_flags=[row for row in report if row["flag"]])


def run_harness(definition, parent, path, *options):
    path.write_text(json.dumps(definition, indent=2) + "\n")
    subprocess.run([sys.executable, "-B", "scripts/try_inputs_v2.py", "--movie", str(parent),
                    "--config", str(path), *options], cwd=ROOT, check=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("check", "pilot", "carry", "report"))
    args = parser.parse_args()
    archive = reference()
    if args.action == "check":
        with TemporaryDirectory(prefix="e290-stair-") as temp:
            run_harness(pilot_config(), PARENT, Path(temp) / "pilot.json", "--check")
    elif args.action == "pilot":
        OUT.mkdir(parents=True, exist_ok=True)
        run_harness(pilot_config(), PARENT, OUT / "pilot.json", "--out", str(OUT / "pilot"))
    else:
        result = pilot_report(archive)
        carries = []
        for root in result["selected"]:
            name = root["trial"]
            if args.action == "carry":
                movie = OUT / "pilot/candidates" / (name + ".fm2")
                run_harness(carry_config(), movie, OUT / (name + ".json"), "--out", str(OUT / name))
            if (OUT / name / "run.json").exists():
                carries.append(carry_report(root))
        print(json.dumps(dict(pilot=result, carry=carries), indent=2))


if __name__ == "__main__":
    main()
