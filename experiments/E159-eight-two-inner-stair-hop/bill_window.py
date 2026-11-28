#!/usr/bin/env python3
"""Bound a stock NES 8-2 lower Bill even with a deeper Mario contact."""

from dataclasses import replace
from functools import cache
import json
from pathlib import Path
import sys


ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "experiments/E114-eight-two-lower-bill-bounce-bound"))
sys.path.insert(0, str(ROOT / "experiments/E127-one-one-flag-contact-model"))
from check import FLOOR_Y, FULL_GRAB_MIN_Y, PROFILES, envelope, latest_launch  # noqa: E402
from screen import Horizontal, digest, motion, rows, signed  # noqa: E402


LOCAL = ROOT / "local/experiments"
START, EXACT, FLAT = 10979, 16, 32
CAP, TARGET, DEEPEST = 40, 3097, 184
PADS = tuple(pad | b for pad in range(16) for b in (0, 64))


def saved_pose(row):
    x16 = int(row["x_page"]) * 4096 + int(row["x"]) * 16 + int(row["x_sub"]) // 16
    return Horizontal(x16=x16, speed=signed(int(row["x_speed"])), force=int(row["x_force"]),
                      cache=int(row["x_absolute"]), moving=int(row["moving"]), facing=int(row["facing"]),
                      collision=int(row["collision"]), state=int(row["state"]),
                      running=int(row["running_speed"]), timer=int(row["running_timer"]))


def check_opening():
    proof = LOCAL / "E017/physics-baseline-001"
    valid = json.loads((proof / "validation.json").read_text())
    trace = proof / "trace.csv"
    assert valid["status"] == "complete" and valid["trace_sha256"] == digest(trace)
    timeline = {int(row["frame"]): row for row in rows(trace)
                if START <= int(row["frame"]) <= START + EXACT}
    start = timeline[START]
    assert tuple(start[key] for key in ("world", "level", "mode", "engine", "state")) == ("7", "1", "1", "8", "0")
    initial = saved_pose(start)
    assert initial == Horizontal(640, speed=0, force=0, cache=0, moving=0, state=0, running=0)
    previous = initial
    for frame in range(START + 1, START + EXACT + 1):
        current = saved_pose(timeline[frame])
        after = motion(replace(previous, state=current.state), int(timeline[frame]["saved_pad"]))
        assert current == after, frame
        previous = current

    terrain = LOCAL / "E025/fresh-r000-001"
    terrain_report = json.loads((terrain / "validation.json").read_text())
    columns = terrain / "columns.csv"
    assert terrain_report["output_sha256"][columns.name] == digest(columns)
    early = {int(r["world_column"]): r["tiles_hex"] for r in rows(columns)
             if r["visit"] == "12" and int(r["world_column"]) < 10}
    assert set(early) == set(range(10))
    assert set(early.values()) == {"00000000000000000000005454"}
    assert initial.x16 + FLAT * CAP <= 120 * 16
    return initial, valid["trace_sha256"], digest(columns)


@cache
def next_motion(pose, ground, pad):
    after = motion(replace(pose, state=0 if ground else 1), pad)
    return replace(after, x16=0, state=0), after.x16


def opening_bound(initial):
    frontier = {replace(initial, x16=0): initial.x16}
    transitions = 0
    for _ in range(EXACT):
        following = {}
        for pose, position in frontier.items():
            for ground, pads in ((True, PADS), (False, (0, 1, 2))):
                for pad in pads:
                    after, delta = next_motion(pose, ground, pad)
                    following[after] = max(following.get(after, 0), position + delta)
                    transitions += 1
        frontier = following
    relaxed = max(position + sum(min(CAP, pose.speed + 2 * age) for age in range(1, FLAT - EXACT + 1))
                  for pose, position in frontier.items())
    return relaxed, transitions, len(frontier)


def bill_window():
    profiles = [row for held, falling in PROFILES for row in envelope(held, falling)]
    delays = {row["updates"] for row in profiles
              if row["highest_numeric_y"] + DEEPEST - FLOOR_Y >= FULL_GRAB_MIN_Y}
    return max((latest_launch(delay) for delay in delays),
               key=lambda row: row["latest_rightward_launch"])


def collect():
    initial, trace_hash, columns_hash = check_opening()
    flat, transitions, states = opening_bound(initial)
    window = bill_window()
    last_launch = window["latest_rightward_launch"]
    x_at_launch = flat + CAP * (last_launch - START - FLAT)
    earliest = START + FLAT + (TARGET * 16 - flat + CAP - 1) // CAP
    assert last_launch == 12214 and x_at_launch < TARGET * 16 and earliest >= 12217
    return dict(observed_opening_updates=EXACT, trace_sha256=trace_hash, columns_sha256=columns_hash,
                relaxed_transitions=transitions, remaining_movement_states=states, granted_stomp_y=DEEPEST,
                latest_suitable_rightward_shot=window, max_flat_x=flat / 16,
                max_x_on_latest_flight=x_at_launch / 16, threshold_x=TARGET, earliest_granted_flight=earliest)


if __name__ == "__main__":
    print(json.dumps(collect(), indent=2))
