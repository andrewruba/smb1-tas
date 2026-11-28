#!/usr/bin/env python3
"""Test rising clearance under the second stock 4-2 brick strip."""

from itertools import groupby, product
import json
from pathlib import Path
import subprocess
import sys


ROOT = Path(__file__).resolve().parents[2]
PARENT = ROOT / "experiments/E130-four-two-shelf-descent"
sys.path.insert(0, str(PARENT))
from scout import LB, RB, ROOM, digest  # noqa: E402


OUT = ROOT / "local/experiments/E151"
MOVIE = PARENT / "candidates/fast-descent.fm2"
MOVIE_SHA256 = "fd9ade2042b3dfac28a0e0df5a33a52f935c3291e4c2d1887a8e5ec1e414df16"
BRANCH, START_JUMP, END = 6921, 6925, 6951
B = "......B."


def edits(pads):
    frame = BRANCH + 1
    spans = []
    for buttons, group in groupby(pads):
        count = sum(1 for _ in group)
        spans.append(dict(frame=frame, length=count, buttons=buttons))
        frame += count
    return spans


def event(name, first, last, when):
    return dict(id=name, kind="diagnostic", start_frame=first, end_frame=last, when={**ROOM, **when})


def config():
    distinct = {}
    for prep, hold, first, length, recovery in product((RB, LB), range(10, 14), range(6925, 6931),
                                                       range(1, 6), (0, 6934, 6937, 6939)):
        brake_end = first + length
        if recovery and recovery < brake_end:
            continue
        pads = []
        for frame in range(BRANCH + 1, END + 1):
            if frame == START_JUMP - 1:
                buttons = prep
            elif first <= frame < brake_end:
                buttons = LB
            elif brake_end <= frame < recovery:
                buttons = B
            else:
                buttons = RB
            if START_JUMP <= frame < START_JUMP + hold:
                buttons = buttons[:-1] + "A"
            pads.append(buttons)
        label = f"p{prep == LB:d}-a{hold}-l{first}-n{length}-r{recovery}"
        distinct.setdefault(tuple(pads), label)
    trials = [dict(id=name, edits=edits(pads)) for pads, name in distinct.items()]
    strip = {"0x006d": 3, "0x0086": {"min": 83, "max": 99}}
    events = [
        event("first-stop", 6936, END, {**strip, "0x0057": 0, "0x0785": 16}),
        event("under-face", 6938, 6944,
              {**strip, "0x0086": {"min": 84, "max": 95}, "0x00ce": {"min": 113, "max": 119},
               "0x009f": {"min": 248, "max": 255}, "0x0057": {"min": 25, "max": 40}, "0x0490": 255}),
        event("inside-foot", 6938, END,
              {**strip, "0x00ce": {"min": 117, "max": 127}, "0x0057": 0, "0x0490": 253, "0x0785": 16}),
        event("upper-support", 6938, END,
              {**strip, "0x00ce": 112, "0x001d": 0, "0x0057": {"min": 25, "max": 40}}),
    ]
    return dict(schema_version=2, branch_frame=BRANCH, end_frame=END, trials=trials,
                milestones=events, references={}, continuations=[],
                trace_windows=[dict(start_frame=6936, end_frame=END)],
                limits=dict(max_episodes=len(trials) + 1,
                            max_emulated_frames=BRANCH + (len(trials) + 2) * (END - BRANCH)))


def main():
    assert digest(MOVIE) == MOVIE_SHA256
    OUT.mkdir(parents=True, exist_ok=True)
    path = OUT / "underpass.json"
    with path.open("x") as stream:
        json.dump(config(), stream, indent=2)
        stream.write("\n")
    subprocess.run([sys.executable, "scripts/try_inputs_v2.py", "--movie", str(MOVIE),
                    "--config", str(path), "--out", str(OUT / "underpass-001"), "--timeout", "210"],
                   cwd=ROOT, check=True)


if __name__ == "__main__":
    main()
