#!/usr/bin/env python3
"""Observe short jumps and direction-dependent contact at the NES 4-2 roof."""

import argparse
from hashlib import sha256
from itertools import groupby, product
import json
from pathlib import Path
import subprocess
import sys
import tempfile


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = ROOT / "local/experiments/E118"
MOVIE = ROOT / "experiments/E117-four-two-interleaved-source-brake/candidates/earlier-world-eight-pipe.fm2"
MOVIE_SHA = "ff849dd0cefc37417535bc432fb8f1b7bcd79d65d2240f62af4e87448b6be3ac"
BRANCH, END = 7597, 7666
N, R, L, LR, B, RB, A, RA, LA = ("........", "R.......", ".L......", "RL......",
                                  "......B.", "R.....B.", ".......A", "R......A", ".L.....A")
ROOM = {"0x075f": 3, "0x075c": 1, "0x0770": 1, "0x0772": 3, "0x000e": 8,
        "0x074e": 1, "0x0750": 47, "0x0751": 0, "0x006d": 3, "0x00b5": 1}
WITNESSES = {"left": (), "neutral": (N,), "right": (R,), "right-two": (R, R)}
PULSES = (7602, 7605, 7607, 7610, 7613, 7615, 7618, 7621)
GROUPS = {"early": range(7621, 7625), "late": range(7625, 7629)}


def edits(pads):
    spans = []
    for _, group in groupby(enumerate(sorted(pads)), key=lambda item: (item[1] - item[0], pads[item[1]])):
        frames = [frame for _, frame in group]
        spans.append(dict(frame=frames[0], length=len(frames), buttons=pads[frames[0]]))
    return spans


def capped_phases(brake):
    phases = {72: ()}
    for frame in range(BRANCH + 1, brake):
        following = {}
        for force, coasts in phases.items():
            following.setdefault((force + 228) % 256, coasts)
            if force >= 208:
                following.setdefault(force - 208, (*coasts, frame))
        phases = following
    return phases


def trial_schedules(group, lines):
    if group == "early":
        assert all(lines[f - 1] == B for f in PULSES)
        for name, response in WITNESSES.items():
            pads = {frame: RB for frame in PULSES}
            pads.update({7624: LR, 7625: N, 7626: A, 7627: RA, 7628: LA})
            pads.update(dict.fromkeys(range(7629, END + 1), L))
            pads.update(enumerate(response, start=7654))
            yield f"witness-{name}", pads
        yield "capped-neutral", dict.fromkeys(range(7658, 7661), N)

    jumps = {"a1": (A,), "a2": (A, A), "a3": (A, A, A), "ar2": (A, RA), "arl3": (A, RA, LA)}
    for brake in GROUPS[group]:
        for (force, coasts), delay, (label, jump) in product(capped_phases(brake).items(), range(2, 6), jumps.items()):
            takeoff = brake + delay
            pads = {f: B if f in coasts else RB for f in range(BRANCH + 1, brake)}
            pads[brake] = LR
            pads.update(dict.fromkeys(range(brake + 1, takeoff), N))
            pads.update(enumerate(jump, start=takeoff))
            pads.update(dict.fromkeys(range(takeoff + len(jump), END + 1), L))
            yield f"b{brake}-f{force}-d{delay}-{label}", pads


def byte(lo, hi):
    return {"min": lo, "max": hi}


def config(group):
    lines = [line.split("|")[2] for line in MOVIE.read_text().splitlines() if line.startswith("|")]
    seen, trials = set(), []
    for name, pads in trial_schedules(group, lines):
        masks = tuple(pads.get(f, lines[f - 1]) for f in range(BRANCH + 1, END + 1))
        if masks not in seen:
            seen.add(masks)
            trials.append(dict(id=name, edits=edits(pads)))
    corner = {**ROOM, "0x0086": byte(184, 189), "0x00ce": byte(37, 47), "0x009f": byte(1, 7),
              "0x0057": 0, "0x0785": 16}
    dropping = {**ROOM, "0x0086": byte(174, 192), "0x00ce": byte(56, 63), "0x0057": byte(216, 255)}
    support = {**ROOM, "0x001d": 0, "0x00ce": 128, "0x0086": byte(132, 191)}
    profiles = (("east-correction", 7630, 7658, {**corner, "0x0045": 2}),
                ("west-correction", 7630, 7658, {**corner, "0x0045": 1}),
                ("west-drop", 7630, 7661, dropping), ("pipe-support", 7640, END, support),
                ("low-support", 7640, END, {**support, "0x00ce": byte(144, 176)}))
    return dict(schema_version=2, branch_frame=BRANCH, end_frame=END, trials=trials,
                milestones=[dict(id=label, kind="diagnostic", start_frame=first, end_frame=last, when=when)
                            for label, first, last, when in profiles], references={}, continuations=[],
                trace_windows=[dict(start_frame=7652, end_frame=7655),
                               dict(start_frame=7660, end_frame=7666)],
                limits=dict(max_episodes=len(trials) + 1,
                            max_emulated_frames=BRANCH + (len(trials) + 2) * (END - BRANCH)))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("group", choices=GROUPS)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    assert sha256(MOVIE.read_bytes()).hexdigest() == MOVIE_SHA
    job = config(args.group)
    command = [sys.executable, "scripts/try_inputs_v2.py", "--movie", str(MOVIE)]
    if args.check:
        with tempfile.TemporaryDirectory() as temp:
            cfg = Path(temp) / "scout.json"
            cfg.write_text(json.dumps(job, indent=2) + "\n")
            subprocess.run([*command, "--config", str(cfg), "--check"], cwd=ROOT, check=True)
        return
    OUT.mkdir(parents=True, exist_ok=True)
    cfg = OUT / f"{args.group}.json"
    with cfg.open("x") as stream:
        stream.write(json.dumps(job, indent=2) + "\n")
    subprocess.run([*command, "--config", str(cfg), "--out", str(OUT / f"{args.group}-001"), "--timeout", "180"],
                   cwd=ROOT, check=True)


if __name__ == "__main__":
    main()
