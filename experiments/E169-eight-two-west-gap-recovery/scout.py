#!/usr/bin/env python3
"""Observe controller-only west-gap falls in stock NES Super Mario Bros."""

import argparse
from hashlib import file_digest
from itertools import groupby, product
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory


ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "local/experiments/E169"
END = 12318
STOCK = ROOT / "movies/reference/happylee-smb-warps-1715M.fm2"
WEST = ROOT / "experiments/E143-eight-two-west-ledge-drop/candidates/west-drop.fm2"
SEEDS = {
    "descent": (STOCK, 12240, "66f28af696f95f642ae962829d51a4d7071ee3255cf39b277c84c6f3ff6e191b"),
    "late": (WEST, 12279, "c2beff38c66dbd38b73aa106f1334f94c7db9adbf338626a62812c6953ea38d9"),
}
NEUTRAL, LEFT, RIGHT, RUN = "........", ".L......", "R.......", "R.....B."
AREA = {"0x075f": 7, "0x075c": 1, "0x0770": 1, "0x0772": 3,
        "0x074e": 1, "0x000e": 8, "0x00b5": 1, "0x006d": 12}


def edits(pads, first):
    cursor = first
    for pad, group in groupby(pads):
        length = sum(1 for _ in group)
        yield dict(frame=cursor, length=length, buttons=pad)
        cursor += length


def descent(branch):
    for launch, hold, brake, length, coast in product(
        range(12244, 12251), (4, 7, 9, 13), (12260, 12263, 12266, 12269), (12, 15, 17, 19), (0, 3)
    ):
        pads = dict.fromkeys(range(branch + 1, END + 1), RUN)
        pads[launch - 1] = LEFT
        pads.update(dict.fromkeys(range(brake, brake + length), LEFT))
        pads.update(dict.fromkeys(range(brake + length, brake + length + coast), NEUTRAL))
        for frame in range(launch, launch + hold):
            pads[frame] = pads[frame][:-1] + "A"
        yield f"j{launch}h{hold}-b{brake}n{length}-c{coast}", tuple(pads.values())


def late(branch):
    steering = (("r", RIGHT), ("rb", RUN))
    for last_left, coast, (label, right) in product(range(12282, 12294), range(8), steering):
        pads = ((LEFT,) * (last_left - branch) + (NEUTRAL,) * coast
                + (right,) * (END - last_left - coast))
        yield f"l{last_left}-c{coast}-{label}", pads


def event(name, start, until, test):
    return dict(id=name, kind="diagnostic", start_frame=start, end_frame=until, when={**AREA, **test})


def config_for(branch, end, trials, milestones, trace):
    return dict(schema_version=2, branch_frame=branch, end_frame=end,
                trials=trials, milestones=milestones, references={}, continuations=[],
                trace_windows=[dict(start_frame=trace[0], end_frame=trace[1])],
                limits=dict(max_episodes=len(trials) + 1,
                            max_emulated_frames=branch + (len(trials) + 2) * (end - branch)))


def build(family, branch):
    histories = descent(branch) if family == "descent" else late(branch)
    trials = [dict(id=label, edits=list(edits(pads, branch + 1))) for label, pads in histories]
    assert len(trials) == (896 if family == "descent" else 192)
    ledge = {"0x0086": {"min": 163, "max": 172}, "0x00ce": 192, "0x001d": 0}
    milestones = [
        event("low-band", 12290, 12310, {"0x0086": {"min": 157, "max": 172},
                                        "0x00ce": {"min": 180, "max": 203}}),
        event("grounded-low", 12290, 12310, ledge),
        event("overlapping-low", 12290, 12310, {**ledge, "0x0086": {"min": 164, "max": 172}}),
    ]
    return config_for(branch, END, trials, milestones, (12289, 12310))


def continue_config(branch):
    end = branch + 12
    trials = []
    for label, pad in (("left", LEFT), ("right", RIGHT), ("neutral", NEUTRAL)):
        for hold in (1, 3):
            pads = (pad[:-1] + "A",) * hold + (RUN,) * (12 - hold)
            trials.append(dict(id=f"{label}-{hold}", edits=list(edits(pads, branch + 1))))
    return config_for(branch, end, trials, [
        event("jump", branch + 1, branch + 1, {"0x001d": 1, "0x009f": {"min": 128, "max": 255}}),
        event("inner-ledge", branch + 1, end, {"0x0086": {"min": 172, "max": 184}, "0x001d": 0}),
    ], (branch, end))


def call(movie, config, destination=None):
    with TemporaryDirectory() as scratch:
        path = Path(scratch) / "inputs.json"
        path.write_text(json.dumps(config, indent=2) + "\n")
        command = [sys.executable, "scripts/try_inputs_v2.py", "--movie", str(movie), "--config", str(path)]
        command += ["--out", str(destination), "--timeout", "240"] if destination else ["--check"]
        subprocess.run(command, cwd=ROOT, check=True)
        if destination:
            (destination / "input-config.json").write_bytes(path.read_bytes())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("family", choices=(*SEEDS, "continuation"))
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--movie", type=Path)
    parser.add_argument("--branch", type=int)
    args = parser.parse_args()
    if args.family == "continuation":
        if args.movie is None or args.branch is None or not 12290 <= args.branch <= 12310:
            parser.error("continuation needs a selected movie and a measured ground frame in 12290–12310")
        movie, config = args.movie, continue_config(args.branch)
        destination = OUT / f"continue-{args.movie.stem}-001"
    else:
        if args.movie is not None or args.branch is not None:
            parser.error("scout families use their pinned original-start movies")
        movie, branch, checksum = SEEDS[args.family]
        with movie.open("rb") as stream:
            assert file_digest(stream, "sha256").hexdigest() == checksum
        config, destination = build(args.family, branch), OUT / f"{args.family}-001"
    call(movie, config, None if args.check else destination)


if __name__ == "__main__":
    main()
