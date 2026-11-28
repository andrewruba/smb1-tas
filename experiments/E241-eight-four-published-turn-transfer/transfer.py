#!/usr/bin/env python3
"""Compare two observed NES 8-4 turns on the stock warps route."""

import argparse
import json
from pathlib import Path
import subprocess
import sys


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = ROOT / "local/experiments/E241"
REFERENCE = ROOT / "experiments/E240-eight-four-fire-mario-comparison"
BASE = ROOT / "movies/reference/happylee-smb-warps-1715M.fm2"
sys.path[:0] = [str(REFERENCE), str(ROOT / "scripts")]
from catalog import capture, room, sample
from observe import OUT as DONOR_OUT, SOURCES, checked, digest, load
import observe_long
from try_inputs_v2 import h, validate_config


START, END = 16354, 16740
ACTIVE = {"0x075f": 7, "0x075c": 3, "0x0770": 1, "0x0772": 3}
WATER = {"0x0750": 2, "0x0751": 0}
DOWN = "..D....."
DONORS = {"mrwint": ("3665M", "3665M-001", 65645), "happy-mars": ("3728M", "3728M-002", 65603)}


def references():
    runtime = load(ROOT / "toolchain.json")
    assert digest(BASE) == runtime["baseline"]["movie_sha256"]
    experiment = load(REFERENCE / "evidence.json")
    keys = {}
    for name, (case, folder, first) in DONORS.items():
        digest_movie = SOURCES[case]["movie_sha256"]
        if case == "3665M":
            report, frames = capture(DONOR_OUT / folder, digest_movie, runtime)
        else:
            report, frames = capture(DONOR_OUT / folder, digest_movie, runtime,
                                     observe_long.WORKER, Path(observe_long.__file__))
        _, pads = checked(case)
        assert report["trace_sha256"] == experiment["movies"][case]["trace_sha256"]
        assert room(frames[first], 3, 3128) and frames[first][0x756] == 2
        load_pose = sample(first + 160, frames[first + 160])
        assert (load_pose["x"], load_pose["y"], load_pose["raw_speed"], load_pose["camera"], load_pose["destination"]) == (
            3456, 113, 1, 3345, [2, 0])
        if name == "mrwint":
            for offset, expected in ((177, (3441.9375, 128, -24)), (178, (3440.3125, 128, -26)),
                                     (194, (3406.4375, 80, -40))):
                point = sample(first + offset, frames[first + offset])
                assert (point["x"], point["y"], point["raw_speed"]) == expected
        assert frames[first + 195][0x0E] == 3 and room(frames[first + 365], 0, 56)
        keys[name] = [row[2].decode() for row in pads[first:first + 195]]
    return keys


def config(donors):
    original = [row.split("|")[2] for row in BASE.read_text().splitlines() if row.startswith("|")]
    trials = [dict(id="stock-repeat", edits=[])]

    def record(tag, controls):
        trials.append(dict(id=tag, edits=[dict(frame=START + offset, length=1, buttons=pad)
                                         for offset, pad in sorted(controls.items())
                                         if pad != original[START + offset - 1]]))

    for name, inputs in donors.items():
        donor = dict(enumerate(inputs, 1))
        record(f"{name}-full", donor)
        record(f"{name}-early-down", {**donor, 194: DOWN})
        prefixes = {stop: {f: pad for f, pad in donor.items() if f <= stop} for stop in (160, 177, 178)}
        for stop, prefix in prefixes.items():
            record(f"{name}-handoff-{stop}", {**prefix, 194: DOWN})
        for offset, horizontal in ((184, ".."), (186, ".."), (187, "R."), (188, ".."), (189, "R.")):
            pad = horizontal + original[START + offset - 1][2:]
            record(f"{name}-pulse-{offset}", {**prefixes[178], offset: pad, 194: DOWN})

    def milestone(label, first, last, conditions, kind="diagnostic"):
        return dict(id=label, kind=kind, start_frame=first, end_frame=last, when={**ACTIVE, **conditions})

    assert len(trials) == 21
    events = [milestone("water-selection", START + 140, START + 193, {**WATER, "0x074e": 3, "0x000e": 8}),
              milestone("entry", START + 190, START + 205, {**WATER, "0x074e": 3, "0x000e": 3}),
              milestone("playable-water", 16710, END, {**WATER, "0x074e": 0, "0x000e": 8,
                                                        "0x006d": 0, "0x0086": 56}, "section")]
    return dict(schema_version=2, branch_frame=START, end_frame=END, trials=trials, milestones=events,
                continuations=[], references={}, trace_windows=[dict(start_frame=START, end_frame=START + 195)],
                limits=dict(max_episodes=22, max_emulated_frames=26_000))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("check", "play"))
    args = parser.parse_args()
    job = config(references())
    validated = validate_config(job, h.read_movie(BASE)[3])
    print(json.dumps(validated["bounds"], indent=2), flush=True)
    if args.action == "play":
        OUT.mkdir(parents=True, exist_ok=True)
        path = OUT / "transfer.json"
        with path.open("x") as stream:
            json.dump(job, stream, indent=2)
        subprocess.run([sys.executable, "-B", str(ROOT / "scripts/try_inputs_v2.py"), "--movie", str(BASE),
                        "--config", str(path), "--out", str(OUT / "run-001"), "--timeout", "150"],
                       cwd=ROOT, check=True)


if __name__ == "__main__":
    main()
