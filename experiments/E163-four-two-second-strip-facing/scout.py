#!/usr/bin/env python3
"""Compare offline NES controller inputs at the second 4-2 brick strip."""

import argparse
import csv
from hashlib import file_digest
from itertools import groupby, product
import json
from pathlib import Path
import subprocess
import sys


ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "local/experiments/E163"
PARENT = ROOT / "experiments/E130-four-two-shelf-descent/candidates/fast-descent.fm2"
PARENT_SHA256 = "fd9ade2042b3dfac28a0e0df5a33a52f935c3291e4c2d1887a8e5ec1e414df16"
BRANCH, SCOUT_END, RECOVER_END = 6921, 6964, 6982
RB, LB, LRB, B = "R.....B.", ".L....B.", "RL....B.", "......B."
ROOM = {"0x075f": 3, "0x075c": 1, "0x0770": 1, "0x0772": 3, "0x074e": 2, "0x000e": 8,
        "0x00b5": 1, "0x0750": 47, "0x0751": 0}
STRIP = {"0x006d": 3, "0x0086": {"min": 83, "max": 97}}


def digest(path):
    with path.open("rb") as stream:
        return file_digest(stream, "sha256").hexdigest()


def event(name, first, last, fields):
    return dict(id=name, kind="diagnostic", start_frame=first, end_frame=last, when={**ROOM, **fields})


def spans(pads, branch):
    frame = branch + 1
    edits = []
    for mask, group in groupby(pads):
        length = sum(1 for _ in group)
        edits.append(dict(frame=frame, length=length, buttons=mask))
        frame += length
    return edits


def config(branch, end, trials, milestones, windows):
    return dict(schema_version=2, branch_frame=branch, end_frame=end, trials=trials,
                milestones=milestones, references={}, continuations=[],
                trace_windows=[dict(start_frame=first, end_frame=last) for first, last in windows],
                limits=dict(max_episodes=len(trials) + 1,
                            max_emulated_frames=branch + (len(trials) + 2) * (end - branch)))


def scout():
    trials = []
    for prep, coast, hold in product(range(6922, 6934), range(3), range(10, 30)):
        jump = prep + coast + 1
        pads = dict.fromkeys(range(BRANCH + 1, SCOUT_END + 1), RB)
        pads[prep] = LRB
        pads.update(dict.fromkeys(range(prep + 1, jump), B))
        pads.update(dict.fromkeys(range(jump, jump + hold), "R.....BA"))
        trials.append(dict(id=f"p{prep}-c{coast}-a{hold}", edits=spans(pads.values(), BRANCH)))

    milestones = [
        event("both-facing", 6922, 6933, {"0x0033": 3, "0x001d": 0, "0x0057": 24}),
        event("strip-stop", 6934, SCOUT_END,
              {**STRIP, "0x0033": 3, "0x0057": 0, "0x0785": 16, "0x00ce": {"min": 112, "max": 136}}),
        event("upper-support", 6934, SCOUT_END, {**STRIP, "0x001d": 0, "0x00ce": 112}),
        event("live-end", SCOUT_END, SCOUT_END, {}),
    ]
    return config(BRANCH, SCOUT_END, trials, milestones, [(6922, SCOUT_END)])


def recover(branch):
    trials = []
    for turn, pulse, restart in product(range(1, 4), (0, 3, 5, 7), range(6, 12)):
        if pulse == turn or pulse >= restart:
            continue
        pads = dict.fromkeys(range(branch + 1, RECOVER_END + 1), B)
        pads[branch + turn] = LB
        if pulse:
            pads[branch + pulse] = RB
        pads.update(dict.fromkeys(range(branch + restart, RECOVER_END + 1), RB))
        trials.append(dict(id=f"l{turn}-p{pulse}-r{restart}", edits=spans(pads.values(), branch)))

    milestones = [event("lower-ground", branch + 1, RECOVER_END, {"0x001d": 0, "0x00ce": 176}),
                  event("last-hold", branch + 1, RECOVER_END, {"0x0785": 1}),
                  event("live-end", RECOVER_END, RECOVER_END, {})]
    return config(branch, RECOVER_END, trials, milestones, [(branch, RECOVER_END)])


def read_rows(path):
    with path.open(newline="") as stream:
        yield from csv.DictReader(stream)


def x_ticks(row):
    return (int(row["x_page"]) * 256 + int(row["x"])) * 16 + int(row["x_sub"]) // 16


def camera_x(row):
    return 256 * int(row["camera_page"]) + int(row["camera_x"])


def origins(deep=False):
    folder = OUT / "scout-001"
    manifest = json.loads((folder / "run.json").read_text())
    path = folder / "milestones.csv"
    assert manifest["status"] == "complete" and manifest["outputs_sha256"][path.name] == digest(path)
    stops = [row for row in read_rows(path) if row["milestone_id"] == "strip-stop" and row["episode_id"] != "baseline"]
    if deep:
        groups = {}
        for row in stops:
            if x_ticks(row) >= 852 * 16 and 117 <= int(row["y"]) <= 127 and int(row["y_speed"]) < 128:
                key = (int(row["frame"]), x_ticks(row), camera_x(row), int(row["y"]), int(row["y_speed"]),
                       int(row["y_fraction"]), int(row["y_dummy"]), int(row["force"]))
                groups.setdefault(key, row)
        ordered = sorted(groups, key=lambda key: (key[0], -key[1]))[:2]
        deepest = sorted(groups, key=lambda key: (-key[1], key[0]))[:2]
        selected = [groups[key] for key in dict.fromkeys(ordered + deepest)]
    else:
        groups = {}
        for row in sorted(stops, key=lambda row: (x_ticks(row) - camera_x(row) * 16, x_ticks(row), -int(row["frame"])),
                          reverse=True):
            key = int(row["frame"]), camera_x(row), int(row["y"])
            groups.setdefault(key, row)
        selected = list(groups.values())[:6]
    for row in selected:
        filename = row["episode_id"] + ".fm2"
        movie = folder / "candidates" / filename
        assert manifest["candidate_sha256"][filename] == digest(movie)
        yield row, movie


def execute(name, movie, job):
    job_path = OUT / f"{name}.json"
    with job_path.open("x") as stream:
        json.dump(job, stream, indent=2)
        stream.write("\n")
    subprocess.run([sys.executable, "scripts/try_inputs_v2.py", "--movie", str(movie), "--config", str(job_path),
                    "--out", str(OUT / f"{name}-001"), "--timeout", "180"], cwd=ROOT, check=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--check", action="store_true")
    mode.add_argument("--recover", action="store_true")
    mode.add_argument("--recover-deep", action="store_true")
    args = parser.parse_args()
    assert digest(PARENT) == PARENT_SHA256
    if args.check:
        sys.path.insert(0, str(ROOT / "scripts"))
        from try_inputs_v2 import h, validate_config

        _, _, _, inputs = h.read_movie(PARENT)
        print(validate_config(scout(), inputs)["bounds"])
        print(validate_config(recover(SCOUT_END), inputs)["bounds"])
        return

    OUT.mkdir(parents=True, exist_ok=True)
    if args.recover or args.recover_deep:
        selected = list(origins(deep=args.recover_deep))
        print(f"{len(selected)} observed stop groups selected for recovery", flush=True)
        for row, movie in selected:
            branch = int(row["frame"])
            execute(f"recovery-{movie.stem}-{branch}", movie, recover(branch))
    else:
        execute("scout", PARENT, scout())


if __name__ == "__main__":
    main()
