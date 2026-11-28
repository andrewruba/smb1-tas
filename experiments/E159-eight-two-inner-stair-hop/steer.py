#!/usr/bin/env python3
"""Enumerate steering on the measured short stock NES 8-2 stair hop."""

import csv
import json
from pathlib import Path
import sys


ROOT = Path(__file__).resolve().parents[2]
LOCAL = ROOT / "local/experiments/E159"
sys.path.insert(0, str(ROOT / "experiments/E127-one-one-flag-contact-model"))
import screen as model  # noqa: E402


FIRST, END = 12360, 12379
MAX_STATES, MAX_UPDATES = 150_000, 3_000_000
LEFT_PROBE = 3294 * 16
SELECTED = {"a1-r0n0-l0", "a2-r12369n1-l2", "a4-r12367n8-l0"}


def tile(x, y):
    return 0x61 if 3296 <= x < 3328 and 80 <= y < 208 else 0


def observations():
    folder = LOCAL / "hop-001"
    report = json.loads((folder / "run.json").read_text())
    trace = folder / "trace.csv"
    assert report["status"] == "complete" and report["counters"]["control_replays"] == 1
    assert report["outputs_sha256"]["trace.csv"] == model.digest(trace)
    exported = {key: {} for key in SELECTED}
    for row in model.rows(trace):
        if row["episode_id"] in exported:
            frame = int(row["frame"])
            if FIRST <= frame <= END:
                exported[row["episode_id"]][frame] = bytes.fromhex(row["ram_hex"])
    start = None
    count = 0
    for key, frames in exported.items():
        prior = model.pose(frames[FIRST])
        start = start or prior
        assert prior == start
        for frame in range(FIRST + 1, END + 1):
            expected, engine = model.step(prior, frames[frame][0x6FC])
            actual = model.pose(frames[frame])
            assert engine == 8 and expected == actual, (key, frame, expected, actual)
            count += 1
            if actual.movement.state == 0:
                break
            prior = actual
    return start, count


def screen(start, hold):
    frontier = {start: b""}
    best, witness = 0, None
    max_states, count = 1, 0
    for frame in range(FIRST + 1, END + 1):
        following = {}
        a = 128 if frame <= FIRST + hold else 0
        for pose, path in frontier.items():
            for lr in (0, 1, 2, 3):
                pad = a | lr
                after, engine = model.step(pose, pad)
                count += 1
                assert engine == 8 and count <= MAX_UPDATES
                x = after.movement.x16
                if 56 <= after.y <= 79 and x > best:
                    best = x
                    witness = dict(frame=frame, x=x / 16, y=after.y, masks=list(path + bytes((pad,))))
                if after.movement.state != 0:
                    following.setdefault(after, path + bytes((pad,)))
        max_states = max(max_states, len(following))
        assert max_states <= MAX_STATES, (hold, frame, max_states)
        frontier = following
    return dict(hold=hold, updates=count, largest_layer=max_states, best=witness,
                reaches_left_probe=best >= LEFT_PROBE)


if __name__ == "__main__":
    model.tile = tile
    start, checked = observations()
    print(json.dumps(dict(matching_native_updates=checked,
                          searches=[screen(start, hold) for hold in range(1, 5)]), indent=2))
