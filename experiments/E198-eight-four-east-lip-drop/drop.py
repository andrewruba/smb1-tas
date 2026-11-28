#!/usr/bin/env python3
"""Compare recorded Super Mario Bros. inputs for dropping from the east pipe lip."""

import argparse
import csv
from itertools import groupby, product
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = ROOT / "local/experiments/E198"
MOVIE = ROOT / "experiments/E066-pipe-top-turn/candidates/far-lip.fm2"
ARCHIVE = ROOT / "local/experiments/E066/far-turn-001/trace.csv"
HARNESS = ROOT / "scripts/try_inputs_v2.py"
RECOVER = ROOT / "experiments/E134-eight-four-shorter-turn-recovery/recover.py"
sys.path.insert(0, str(RECOVER.parent))
from recover import camera_x, digest, ram_state, remaining_motion, x_ticks  # noqa: E402


PINS = {
    MOVIE: "2681c7f64fc5f38b425de8a59441f43a36456cb1224d0abb86055584c7fa066e",
    ARCHIVE: "708f9736e48cd193bc888964b49125c2940ec084389ce6aa5fc4119df9d6159b",
    HARNESS: "07ecd93be8ae9d95252d8dbef9f5d01f26a57892f14695f63b66189afa3de06a",
    RECOVER: "85d997df00713071881e97925a205ad58367c3d6f536d875bef0ed866a637dc8",
}
BRANCH, END, MOUTH = 16488, 16532, 3404 * 16 + 15
LEFT, BOTH, COAST = ".L....B.", "RL....B.", "......B."
ROOM = {"0x075f": 7, "0x075c": 3, "0x0770": 1, "0x0772": 3,
        "0x074e": 3, "0x000e": 8, "0x00b5": 1}
FLOOR = {**ROOM, "0x001d": 0, "0x00ce": 128, "0x006d": 13,
         "0x0086": {"min": 94, "max": 178}, "0x0490": 255,
         "0x0785": 0, "0x0723": 0}
WATER = {"0x0750": 2, "0x0751": 0}


def schedules():
    coasts = [(0, 0), *product(range(16490, 16497), range(2, 9))]
    seen = set()
    plans = {}
    for (name, departure), (first, hold), pulse in product(
        (("left", LEFT), ("both", BOTH)), coasts, (0, *range(16501, 16505)),
    ):
        pads = [departure] + [LEFT] * (END - BRANCH - 1)
        if hold:
            offset = first - BRANCH - 1
            pads[offset:offset + hold] = [COAST] * hold
        if pulse:
            pads[pulse - BRANCH - 1] = BOTH
        history = tuple(pads)
        if history in seen:
            continue
        seen.add(history)
        plans[f"{name}-c{first}x{hold}-p{pulse}"] = history
    assert len(plans) == 488
    return plans


def edits(pads):
    frame = BRANCH + 1
    result = []
    for buttons, group in groupby(pads):
        length = sum(1 for _ in group)
        result.append(dict(frame=frame, length=length, buttons=buttons))
        frame += length
    return result


def configuration(plans):
    conditions = {"water": {**ROOM, **WATER}, "floor": FLOOR,
                  "loaded-floor": {**FLOOR, **WATER}}
    return dict(
        schema_version=2, branch_frame=BRANCH, end_frame=END,
        trials=[dict(id=label, edits=edits(pads)) for label, pads in plans.items()],
        milestones=[dict(id=label, kind="diagnostic", start_frame=BRANCH + 1,
                         end_frame=END, when=when) for label, when in conditions.items()],
        references={}, continuations=[],
        trace_windows=[dict(start_frame=BRANCH + 1, end_frame=END)],
        limits=dict(max_episodes=len(plans) + 1,
                    max_emulated_frames=BRANCH + (len(plans) + 2) * (END - BRANCH)),
    )


def observations(path):
    with path.open(newline="") as stream:
        for row in csv.DictReader(stream):
            yield row["episode_id"], int(row["frame"]), bytes.fromhex(row["ram_hex"])


def position(ram, frame):
    return dict(frame=frame, x=x_ticks(ram) / 16, y=ram[0xCE],
                state=ram[0x1D], speed=ram_state(ram)[0], facing=ram[0x33],
                camera=camera_x(ram), pointer=ram[0x750], entrance=ram[0x751])


def historical_controls():
    labels = ("j16489-h0-l16489-r0", "j16489-h0-l16492-r0")
    rows = {label: position(ram, frame) for label, frame, ram in observations(ARCHIVE)
            if frame == 16512 and label in labels}
    immediate, later = (rows[label] for label in labels)
    assert (immediate["x"], immediate["speed"], immediate["camera"]) == (3447.9375, -6, 3337)
    assert (later["x"], later["speed"], later["camera"]) == (3467.0, 17, 3355)
    return rows


def matches(ram, conditions):
    for address, expected in conditions.items():
        value = ram[int(address, 16)]
        if isinstance(expected, dict):
            if not expected["min"] <= value <= expected["max"]:
                return False
        elif value != expected:
            return False
    return True


def inspect(plans):
    folder = OUT / "drop-001"
    trace = folder / "trace.csv"
    manifest = folder / "run.json"
    report = json.loads(manifest.read_text())
    assert report["status"] == "complete", report["status"]
    assert report["counters"]["episodes"] == len(plans) + 1
    assert report["counters"]["control_replays"] == 1
    assert digest(trace) == report["outputs_sha256"][trace.name]
    support = {}
    floor = {}
    loaded = {}
    first = {}
    projected = []
    terminal = []
    for label, frame, ram in observations(trace):
        if label not in plans or not matches(ram, ROOM):
            continue
        if x_ticks(ram) >= 3421 * 16 and ram[0x1D] != 0:
            support.setdefault(label, position(ram, frame))
        if matches(ram, WATER):
            loaded.setdefault(label, position(ram, frame))
        if matches(ram, FLOOR):
            floor.setdefault(label, position(ram, frame))
            if label in loaded:
                first.setdefault(label, position(ram, frame))
                prediction = x_ticks(ram) + remaining_motion(ram_state(ram)[0], frame)
                projected.append((prediction, frame, label, position(ram, frame)))
                if frame == END:
                    terminal.append(projected[-1])

    def result(row):
        if row is None:
            return None
        prediction, _, label, pose = row
        return dict(episode=label, departure=support.get(label), first_floor=floor[label],
                    first_water_selection=loaded[label], first_loaded_floor=first[label],
                    pose=pose, projected_deadline_x=prediction / 16,
                    east_of_mouth=(prediction - MOUTH) / 16)

    best = result(min(projected, default=None))
    end = result(min(terminal, default=None))
    earliest = min(first, key=lambda label: (first[label]["frame"], label), default=None)
    return dict(pins={str(path.relative_to(ROOT)): value for path, value in PINS.items()},
                historical_controls=historical_controls(), counters=report["counters"],
                native_run_manifest_sha256=digest(manifest), native_trace_sha256=digest(trace),
                departures=len(support), lower_floor_landings=len(floor),
                water_selections=len(loaded), loaded_floor_histories=len(first),
                earliest_loaded_floor=dict(episode=earliest, **first[earliest]) if earliest else None,
                relaxed_qualifying_histories=len({row[2] for row in projected if row[0] <= MOUTH}),
                best_projection=best, best_at_16532=end)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("check", "play", "inspect"))
    args = parser.parse_args()
    for path, expected in PINS.items():
        assert digest(path) == expected, path
    plans = schedules()
    config = configuration(plans)
    if args.action == "inspect":
        print(json.dumps(inspect(plans), indent=2))
        return
    historical_controls()
    cmd = [sys.executable, str(HARNESS), "--movie", str(MOVIE)]
    if args.action == "check":
        with TemporaryDirectory() as temp:
            path = Path(temp) / "drop.json"
            path.write_text(json.dumps(config, indent=2) + "\n")
            subprocess.run([*cmd, "--config", str(path), "--check"], cwd=ROOT, check=True)
        return
    OUT.mkdir(parents=True, exist_ok=True)
    path = OUT / "drop.json"
    with path.open("x") as stream:
        stream.write(json.dumps(config, indent=2) + "\n")
    subprocess.run([*cmd, "--config", str(path), "--out", str(OUT / "drop-001"),
                    "--timeout", "180"], cwd=ROOT, check=True)


if __name__ == "__main__":
    main()
