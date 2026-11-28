#!/usr/bin/env python3
"""Measure controller changes during an early descent from the 4-2 roof."""

import argparse
import csv
from itertools import groupby, product
import json
from pathlib import Path
import subprocess
import sys


ROOT = Path(__file__).resolve().parents[2]
E197 = ROOT / "experiments/E197-four-two-preactivation-roof-hop"
sys.path[:0] = [str(E197), str(ROOT / "scripts")]
from scout import fall, roof
from try_inputs_v2 import h, validate_config


OUT = ROOT / "local/experiments/E243"
PARENT = E197 / "candidates/prelock-pipe-support.fm2"
PARENT_HASH = "9f4e6fd3ca77e0413df4c0a4f4dcdc4aa6a7bb11ec2062a699df8a2c8a6916b1"
PINNED = ROOT / "local/experiments/E197/fceux-prelock-pipe-support-001"
BRANCH, END = 7606, 7662
LAUNCH = 7590
HOLDS, BRAKES, BUTTONS = range(17, 22), range(7615, 7618), (64, 65, 66, 67)


def arc_window(hold):
    state = (32, -5, 0, 0)
    for frame in range(LAUNCH, 7643):
        rising = frame == LAUNCH or (frame < LAUNCH + hold and state[1] < 0)
        state = fall(state, 40 if rising else 144)
        if state[0] >= 37 and state[1] > 0:
            return frame
    raise ValueError(f"No descending corner window for A hold {hold}")


def edits(hold, brake, corner):
    first = arc_window(hold)
    masks = []
    for frame in range(BRANCH + 1, END + 1):
        directions = 65 if frame < brake else 66
        if first <= frame < first + len(corner):
            directions = corner[frame - first]
        masks.append(roof.mask(directions | (128 if frame < LAUNCH + hold else 0)))
    frame = BRANCH + 1
    for buttons, group in groupby(masks):
        length = sum(1 for _ in group)
        yield dict(frame=frame, length=length, buttons=buttons)
        frame += length


def milestone(label, first, last, extra):
    return dict(id=label, kind="diagnostic", start_frame=first, end_frame=last,
                when={**roof.AREA, **extra})


def config(brake):
    trials = []
    for hold, corner in product(HOLDS, product(BUTTONS, repeat=3)):
        steering = "".join(str(buttons & 3) for buttons in corner)
        trials.append(dict(id=f"a{hold}-b{brake}-s{steering}", edits=list(edits(hold, brake, corner))))

    band = {"0x00ce": {"min": 32, "max": 55}}
    markers = [
        milestone("corner", 7631, 7645, {**band, "0x0490": {"min": 0, "max": 254}}),
        milestone("roof", 7631, 7650, {"0x00ce": 32, "0x001d": 0}),
        milestone("clearance", 7635, 7651, {"0x00ce": {"min": 56, "max": 63},
                                         "0x001d": 2, "0x0057": {"min": 128, "max": 255}}),
        milestone("support", 7645, END, {"0x00ce": 128, "0x001d": 0,
                                         "0x006d": 3, "0x0086": {"min": 148, "max": 188}}),
        milestone("control", 7660, 7660, {}),
    ]
    return dict(schema_version=2, branch_frame=BRANCH, end_frame=END, trials=trials,
                milestones=markers, references={}, continuations=[],
                trace_windows=[dict(start_frame=BRANCH, end_frame=BRANCH)],
                limits=dict(max_episodes=len(trials) + 1,
                            max_emulated_frames=BRANCH + (len(trials) + 2) * (END - BRANCH)))


def read_rows(path):
    with path.open(newline="") as stream:
        yield from csv.DictReader(stream)


def pinned():
    assert roof.digest(PARENT) == PARENT_HASH
    record = json.loads((PINNED / "validation.json").read_text())
    path = PINNED / "trace.csv"
    assert record["status"] == "complete" and record["hashes"]["movie"] == PARENT_HASH
    assert record["trace_sha256"] == roof.digest(path)
    return {int(row["frame"]): bytes.fromhex(row["ram_hex"]) for row in read_rows(path)}, roof.digest(path)


def run_configs(action):
    _, _, _, controls = h.read_movie(PARENT)
    assert [arc_window(hold) for hold in HOLDS] == [7633, 7635, 7636, 7637, 7637]
    for brake in BRAKES:
        job = config(brake)
        validated = validate_config(job, controls)
        if action == "check":
            print(brake, validated["bounds"])
            continue
        path = OUT / f"brake-{brake}.json"
        with path.open("x") as stream:
            json.dump(job, stream, indent=2)
            stream.write("\n")
        subprocess.run([sys.executable, "scripts/try_inputs_v2.py", "--movie", str(PARENT),
                        "--config", str(path), "--out", str(OUT / f"brake-{brake}-001")],
                       cwd=ROOT, check=True)


def describe(row):
    ram = bytes.fromhex(row["ram_hex"])
    frame, x, raw = int(row["frame"]), roof.position(ram), roof.ram_state(ram)[0]
    return dict(id=row["episode_id"], frame=frame, x=x / 16, y=ram[0xCE], speed=raw,
                force=ram[0x705], collision=ram[0x490],
                relaxed_deadline_x=roof.optimistic_x(frame, x, raw) / 16)


def verify_witness(label, trial, suffix):
    movie = Path(__file__).with_name("candidates") / f"{label}.fm2"
    brake = trial.split("-")[1][1:]
    native = OUT / f"brake-{brake}-001"
    native_report = json.loads((native / "run.json").read_text())
    assert roof.digest(movie) == native_report["candidate_sha256"][f"{trial}.fm2"]
    folder = OUT / f"fceux-{label}-{suffix}"
    recorded = json.loads((folder / "validation.json").read_text())
    trace = folder / "trace.csv"
    runtime = json.loads((ROOT / "toolchain.json").read_text())
    assert recorded["status"] == "complete" and recorded["trace_sha256"] == roof.digest(trace)
    assert recorded["hashes"]["movie"] == roof.digest(movie)
    assert recorded["hashes"]["emulator"] == runtime["fceux"]["binary_sha256"]
    assert recorded["hashes"]["rom"] == runtime["baseline"]["rom_file_sha256"]
    replayed = {int(row["frame"]): row["ram_hex"] for row in read_rows(trace)}
    assert list(replayed) == list(range(BRANCH, END + 1))
    matched = {}
    for filename in ("trace.csv", "milestones.csv"):
        for row in read_rows(native / filename):
            if row["episode_id"] != trial:
                continue
            assert replayed[int(row["frame"])] == row["ram_hex"]
            matched[row.get("milestone_id", "root")] = int(row["frame"])
    assert "root" in matched and "support" in matched
    return dict(trial=trial, movie_sha256=roof.digest(movie), trace_sha256=roof.digest(trace),
                matched_full_ram=matched)


def report(saved, trace_hash):
    batches, records = [], {}
    for brake in BRAKES:
        folder = OUT / f"brake-{brake}-001"
        result = json.loads((folder / "run.json").read_text())
        path = folder / "milestones.csv"
        assert result["status"] == "complete" and result["counters"]["control_replays"] == 1
        assert roof.digest(path) == result["outputs_sha256"][path.name]
        hits = list(read_rows(path))
        control = next(row for row in hits if row["episode_id"] == "baseline"
                       and row["milestone_id"] == "control")
        assert bytes.fromhex(control["ram_hex"]) == saved[7660]
        branch_trace = folder / "trace.csv"
        assert roof.digest(branch_trace) == result["outputs_sha256"][branch_trace.name]
        roots = list(read_rows(branch_trace))
        assert roots and all(int(row["frame"]) == BRANCH and
                             bytes.fromhex(row["ram_hex"]) == saved[BRANCH] for row in roots)
        batches.append(dict(brake=brake, distinct_movies=result["distinct_movie_count"],
                            milestones_sha256=roof.digest(path)))
        for hit in hits:
            label, name = hit["milestone_id"], hit["episode_id"]
            if name != "baseline" and label != "control":
                records.setdefault(label, {})[name] = describe(hit)
    summary = {}
    for label, entries in records.items():
        by_pose = sorted(entries.values(), key=lambda item: (item["relaxed_deadline_x"], item["frame"]))
        summary[label] = dict(histories=len(entries), leaders=by_pose[:4])
    corners = records.get("corner", {})
    contacted = [entry for name, entry in records.get("support", {}).items() if name in corners]
    return dict(parent_sha256=PARENT_HASH, parent_trace_sha256=trace_hash, batches=batches,
                milestones=summary, best_contacted_support=min(
                    contacted, key=lambda item: item["relaxed_deadline_x"], default=None),
                eligible_supports=sum(state["relaxed_deadline_x"] * 16 <= roof.MOUTH
                                      for state in records.get("support", {}).values()),
                pinned=dict(roof_reland=verify_witness("roof-reland", "a17-b7616-s302", "001"),
                            corner_contact=verify_witness("corner-contact", "a20-b7616-s222", "002")))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("check", "run", "report"))
    args = parser.parse_args()
    saved, trace_hash = pinned()
    if args.action == "report":
        print(json.dumps(report(saved, trace_hash), indent=2))
    else:
        if args.action == "run":
            OUT.mkdir(parents=True, exist_ok=True)
        run_configs(args.action)


if __name__ == "__main__":
    main()
