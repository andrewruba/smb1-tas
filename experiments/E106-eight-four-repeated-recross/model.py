#!/usr/bin/env python3
"""Check repeated 8-4 camera crossings against archived player states."""
import csv
from functools import lru_cache
from hashlib import file_digest
from itertools import product
import json
from pathlib import Path
import sys


ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "local/experiments/E106"
sys.path.insert(0, str(ROOT / "experiments/E017-acceleration-physics/wall"))
from ground_model import step


ARCHIVES = {
    "phase-e092-001": "918f16e1bbf79315e955235022c2585488897f4be2443ba869395d3d3265b717",
    "phase-e063-001": "8ca59739f2b6bad1738e5ec671b0e9f60f14945e9f6e7fc1363c5bc106cc7686",
}
BUTTONS = "RLDUTSBA"
FIELDS = ("speed", "force", "absolute", "facing", "moving", "running_speed", "running_timer")
ADDRESSES = (0x57, 0x705, 0x700, 0x33, 0x45, 0x703, 0x783)
LOW, HIGH = 3453 * 256, 3456 * 256 - 16
DEADLINE = 16518


def digest(path):
    with path.open("rb") as stream:
        return file_digest(stream, "sha256").hexdigest()


def snapshot(ram):
    values = [ram[a] for a in ADDRESSES]
    if values[0] >= 128:
        values[0] -= 256
    x = (ram[0x6d] * 256 + ram[0x86]) * 256 + ram[0x400]
    camera = ram[0x71a] * 256 + ram[0x71c]
    assert x % 16 == 0
    return (x, camera, *values)


def floor(ram):
    return tuple(ram[i] for i in (0x75f, 0x75c, 0x0e, 0x74e, 0xb5,
                                  0x1d, 0xce, 0x490, 0x785, 0x723)) == (
        7, 3, 8, 3, 1, 0, 128, 255, 0, 0)


@lru_cache(maxsize=100000)
def motion(values, mask):
    before = dict(zip(FIELDS, values))
    before["x256"] = 0
    after = step(before, mask)
    return after["x256"], tuple(after[field] for field in FIELDS)


def following(state, mask):
    x, camera, *values = state
    distance, after = motion(tuple(values), mask)
    movement = (x + distance) // 256 - x // 256
    relative = x // 256 - camera
    if movement > 0 and relative >= 80:
        camera += movement - int(relative < 112 and movement >= 2)
    return (x + distance, camera, *after)


def inputs(raw):
    return "".join(button if raw & (1 << index) else "." for index, button in enumerate(BUTTONS))


MASKS = tuple(inputs(down + run + direction)
              for down, run, direction in product((0, 4), (0, 64), range(4)))


def archived():
    starts = {16508: {}, 16509: {}}
    comparisons = 0
    for archive, expected in ARCHIVES.items():
        path = ROOT / "local/experiments/E093" / archive / "trace.csv"
        assert digest(path) == expected
        previous = None
        with path.open(newline="") as stream:
            for row in csv.DictReader(stream):
                trial, frame = row["episode_id"], int(row["frame"])
                if not 16508 <= frame <= 16512:
                    continue
                ram = bytes.fromhex(row["ram_hex"])
                if not floor(ram):
                    previous = None
                    continue
                state = snapshot(ram)
                x, camera, speed, *_ = state
                assert ram[0x755] == x // 256 - camera
                mask = inputs(ram[0x6fc])
                if previous and previous[:2] == (trial, frame - 1) and mask in MASKS:
                    assert following(previous[2], mask) == state, (archive, trial, frame)
                    comparisons += 1
                previous = (trial, frame, state)
                if frame in starts and LOW <= x <= HIGH and camera in (3342, 3343):
                    if ram[0x703] == 40 and 0 <= speed <= 13 and ram[0x755] == 112:
                        starts[frame].setdefault(state, (archive, trial, frame))
    assert comparisons > 0
    return starts, comparisons


def evaluate():
    starts, comparisons = archived()
    active, hits = {}, {}
    transitions = 0
    counts = {}
    for frame in range(16508, DEADLINE):
        for state, origin in starts.get(frame, {}).items():
            active.setdefault(state, (origin, ()))
        next_layer = {}
        for before, (origin, masks) in active.items():
            for mask in MASKS:
                after = following(before, mask)
                transitions += 1
                assert transitions <= 6000000
                if not LOW <= after[0] <= HIGH:
                    continue
                if after[1] >= 3345:
                    hits.setdefault((frame + 1, after), (origin, (*masks, mask)))
                else:
                    next_layer.setdefault(after, (origin, (*masks, mask)))
        counts[frame + 1] = len(next_layer)
        active = next_layer
    first = min((frame for frame, _ in hits), default=None)
    selected = []
    for (frame, state), (origin, masks) in sorted(
            hits.items(), key=lambda row: (row[0][0], row[0][1][0], row[0][1][2], row[1][0], row[1][1]))[:24]:
        archive, trial, branch = origin
        selected.append(dict(archive=archive, trial=trial, branch_frame=branch,
                             predicted_frame=frame, x=state[0] / 256, camera=state[1],
                             speed=state[2], pads=masks))
    return dict(archives=ARCHIVES, compared_ground_updates=comparisons,
                distinct_archive_starts={frame: len(states) for frame, states in starts.items()},
                transitions=transitions, layer_counts=counts, camera_hits=len(hits),
                first_camera_frame=first, selected=selected)


if __name__ == "__main__":
    result = evaluate()
    OUT.mkdir(parents=True, exist_ok=True)
    path = OUT / "model.json"
    with path.open("x") as stream:
        stream.write(json.dumps(result, indent=2) + "\n")
    print(json.dumps({key: value for key, value in result.items() if key != "selected"}, indent=2))
