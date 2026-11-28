#!/usr/bin/env python3
"""Replay new stock NES 1-1 exit phases through the playable 1-2 split."""

import argparse
import csv
import json
from itertools import groupby
from pathlib import Path
import runpy
import subprocess
import sys
import tempfile

from screen import BRANCH, END, MOVIE, OUT, ROOT, SUPPORT, digest


TIMING_END = 2520
EARLY_STAIR = ROOT / "experiments/E167-one-one-early-stair-input-screen/candidates/closest-contact.fm2"
ACTIVE = {"0x075f": 0, "0x0770": 1, "0x0772": 3}
SURFACE = {**ACTIVE, "0x075c": 0, "0x074e": 1, "0x0750": 194, "0x0751": 0}
PLAYABLE = {**ACTIVE, "0x075c": 1, "0x074e": 2, "0x0750": 192, "0x0751": 0, "0x000e": 8,
            "0x006d": 0}


def selected():
    phases = {}
    for arm in ("short", "long"):
        folder = OUT / f"{arm}-001"
        report = json.loads((folder / "run.json").read_text())
        path = folder / "paths.csv"
        assert report["status"] == "complete" and digest(path) == report["outputs_sha256"][path.name]
        with path.open(newline="") as stream:
            for row in csv.DictReader(stream):
                if row["kind"] != "final" or (float(row["x"]), int(row["signed_speed"])) != (2669.0625, 40):
                    continue
                key = tuple(int(row[k]) for k in ("y", "state", "force"))
                phases.setdefault(key, bytes.fromhex(row["masks_hex"]))
    assert 0 < len(phases) <= 16
    return phases


def edits(masks, unchanged, buttons):
    changed = [(i, mask) for i, mask in enumerate(masks) if mask != unchanged[i]]
    for (_, mask), group in groupby(enumerate(changed), key=lambda entry: (entry[1][0] - entry[0], entry[1][1])):
        frames = [entry[1][0] for entry in group]
        pad = "".join(key if mask & (1 << (7 - bit)) else "." for bit, key in enumerate(buttons))
        yield dict(frame=BRANCH + 1 + frames[0], length=len(frames), buttons=pad)


def event(label, first, last, when, kind="diagnostic"):
    return dict(id=label, kind=kind, start_frame=first, end_frame=last, when=when)


def configuration():
    harness = runpy.run_path(str(SUPPORT / "search.py"))["h"]
    _, _, _, parent = harness.read_movie(MOVIE)
    _, _, _, other = harness.read_movie(EARLY_STAIR)
    assert parent[:BRANCH] == other[:BRANCH]
    assert len(parent) == len(other) and all((a[0], a[2]) == (b[0], b[2]) for a, b in zip(parent, other))
    unchanged = bytes(row[1] for row in parent[BRANCH:TIMING_END])
    endings = {"surface": unchanged[END - BRANCH:],
               "stairs": bytes(row[1] for row in other[END:TIMING_END])}
    distinct = {}
    for (y, state, force), prefix in selected().items():
        assert len(prefix) == END - BRANCH
        for name, suffix in endings.items():
            masks = prefix + suffix
            if masks != unchanged:
                distinct.setdefault(masks, f"y{y}-s{state}-f{force}-{name}")
    trials = [dict(id=name, edits=list(edits(masks, unchanged, harness.BUTTONS)))
              for masks, name in distinct.items()]
    milestones = [event("exit-phase", END, END, {**SURFACE, "0x000e": 8}),
                  event("direct-grab", 1278, 1300, {**SURFACE, "0x000e": 5, "0x001d": 3}),
                  event("castle", 1330, 1550, {**SURFACE, "0x000e": 5, "0x0746": 2}),
                  event("timer", 1550, 1890, {**SURFACE, "0x000e": 5, "0x0746": 4, "0x0796": 6}),
                  event("one-two", 2330, TIMING_END, PLAYABLE, "section")]
    return dict(schema_version=2, branch_frame=BRANCH, end_frame=TIMING_END, trials=trials,
                milestones=milestones, trace_windows=[dict(start_frame=1278, end_frame=1290)],
                references={}, continuations=[], limits=dict(max_episodes=len(trials) + 1,
                    max_emulated_frames=BRANCH + (len(trials) + 2) * (TIMING_END - BRANCH)))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    payload = json.dumps(configuration(), indent=2) + "\n"
    command = [sys.executable, "scripts/try_inputs_v2.py", "--movie", str(MOVIE)]
    if args.check:
        with tempfile.TemporaryDirectory() as temp:
            config = Path(temp) / "inputs.json"
            config.write_text(payload)
            subprocess.run([*command, "--config", str(config), "--check"], cwd=ROOT, check=True)
    else:
        config = OUT / "carry.json"
        with config.open("x") as stream:
            stream.write(payload)
        subprocess.run([*command, "--config", str(config), "--out", str(OUT / "carry-001"),
                        "--timeout", "240"], cwd=ROOT, check=True)
