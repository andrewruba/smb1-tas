#!/usr/bin/env python3
"""Rank ordinary NES walljump inputs from real 8-4 pipe footholds."""

import argparse
import csv
from functools import lru_cache
from itertools import product
import json
from pathlib import Path
import sys
from typing import NamedTuple


ROOT = Path(__file__).resolve().parents[2]
LOCAL = ROOT / "local/experiments"
OUT = LOCAL / "E155"
sys.path.insert(0, str(ROOT / "experiments/E129-eight-four-raised-side-clearance"))
from entrance_bound import GEOMETRY, horizontal, masked_step  # noqa: E402


START, STEER_END, END = 16163, 16169, 16183
NEAR = 2436 * 16 - 1
MAX_STATES, MAX_TRANSITIONS = 350_000, 15_000_000
GROUND = tuple(dict.fromkeys(lr | extra for extra, lr in product((0, 64, 4, 8), range(4))))
PINNED = (
    "E129/fceux-three-update-arc-001",
    "E119/fceux-fast-early-support-001",
    "E119/fceux-closest-down-001",
    "E153/fceux-raised-001",
)
ARCHIVES = {
    "E081/elevated-forward-001": "1482e764d02068c4a121d7d6970861cad4fc2099c61d3c63d635a5fd34b80c3c",
    "E081/elevated-reverse-001": "3573a47c1c13842bb5422fed2874602feb7ee2a331e531fa03c53ba2da4ea102",
    "E088/wall-e044-001": "0b9dccf1762e18fd3a11c0b6305761e28b573b764d954c789444e44621a00351",
    "E088/wall-early-001": "257bf90f91ffb78c7ee902cef8900494fe35b694c0a6a6d3fc50b6c5b99edbe9",
    "E102/support-checked-001": "387558dc5872cb96041cbda533eaf90b1ef8ce26138e8db77cd6ad6f67f6621f",
    "E109/scout-001": "55cc2485077e6b17323eb9a181ca876efd61b30a3e92f35aa34664b19f7ac06c",
    "E153/wall-001": "0921a417a2e7bc510953705aebf4c2e86f0aae94f74080268412a6609ae90c14",
}


class Pose(NamedTuple):
    x: int
    y: int
    motion: tuple
    state: int
    vy: int
    force: int
    fraction: int
    gravity: int
    fall: int
    previous_a: bool
    sides: int


def signed(byte):
    return (byte + 128) % 256 - 128


def observed(ram):
    assert ram[0x400] % 16 == 0 and not ram[0x704]
    x = (ram[0x6D] * 256 + ram[0x86]) * 16 + ram[0x400] // 16
    motion = (signed(ram[0x57]), ram[0x705], ram[0x700], ram[0x33], ram[0x45], bool(ram[0x703]), ram[0x783])
    return Pose(x, ram[0xCE], motion, ram[0x1D], signed(ram[0x9F]), ram[0x433], ram[0x416],
                ram[0x709], ram[0x70A], bool(ram[0x0D] & 128), ram[0x490] & 3)


def rows(path):
    with path.open(newline="") as stream:
        yield from csv.DictReader(stream)


def geometry():
    validation = json.loads((GEOMETRY / "validation.json").read_text())
    path = GEOMETRY / "columns.csv"
    assert horizontal.digest(path) == validation["output_sha256"][path.name]
    columns = {int(r["world_column"]): bytes.fromhex(r["tiles_hex"]) for r in rows(path)
               if r["visit"] == "15" and 148 <= int(r["world_column"]) <= 154}
    assert set(columns) == set(range(148, 155))
    assert (columns[152][4], columns[153][4]) == (16, 17)
    return columns


TILES = geometry()


def solid(x, y):
    tiles = TILES.get(x // 16)
    return tiles is not None and 32 <= y < 240 and tiles[(y - 32) // 16] not in (0, 0x5F)


@lru_cache(maxsize=262_144)
def horizontal_move(motion, args, sides):
    return masked_step(motion, args, sides)


def step(old, pad):
    x, y, motion, state, vy, force, fraction, gravity, fall, previous, sides = old
    grounded = state == 0
    held = bool(pad & 128)
    launch = grounded and held and not previous
    if launch:
        state = 1
        vy, gravity, fall = (-5, 40, 144) if motion[2] >= 25 else (
            (-4, 30, 96) if motion[2] >= 16 else (-4, 32, 112))
        force = fraction = 0
    args = horizontal.input_class(pad, grounded, grounded and not launch)
    motion = horizontal_move(motion, args, sides)
    x += motion[0]
    if grounded and not launch:
        state = 2
    else:
        if state == 2 or vy >= 0 or not (launch or previous and held):
            gravity = fall
        carry, fraction = divmod(fraction + force, 256)
        y += vy + carry
        carry, force = divmod(force + gravity, 256)
        vy += carry
        if vy >= 4 and force >= 128:
            vy = 4
            force = 0

    sides = 3
    px = x // 16

    def impede(direction):
        nonlocal x, motion, sides
        speed = motion[0]
        if direction == 1 and speed >= 0:
            x -= 16
            motion = (0, *motion[1:])
        elif direction == 2 and speed <= 0:
            x += 16
            motion = (0, *motion[1:])
        sides &= ~direction

    if 16 <= y < 207 and vy < 0 and y % 16 >= 4 and solid(px + 8, y + 18):
        vy = 1
    deep_foot = False
    if 0 <= y < 207 and vy >= 0 and (solid(px + 3, y + 32) or solid(px + 12, y + 32)):
        deep_foot = y % 16 >= 5
        if deep_foot:
            impede(motion[4])
        else:
            y &= 240
            state = vy = force = 0
    if not deep_foot and 8 <= y < 207:
        if solid(px + 2, y + 24):
            impede(2)
        elif solid(px + 13, y + 24):
            impede(1)
    return Pose(x, y, motion, state, vy, force, fraction, gravity, fall, held, sides)


def validate():
    checked = {}
    for archive in PINNED:
        folder = LOCAL / archive
        path = folder / "trace.csv"
        report = json.loads((folder / "validation.json").read_text())
        assert report["status"] == "complete" and horizontal.digest(path) == report["trace_sha256"]
        last = None
        count = 0
        for row in rows(path):
            if not START <= int(row["frame"]) <= END:
                continue
            ram = bytes.fromhex(row["ram_hex"])
            if ram[0xE] != 8:
                break
            pose = observed(ram)
            if last is not None:
                guess = step(last, ram[0x6FC])
                assert guess == pose, (archive, row["frame"], guess, pose)
                count += 1
            last = pose
        assert count > 0
        checked[archive] = count
    return checked


def wall_starts():
    cases = {}
    sources = {}
    for archive in (*PINNED, *ARCHIVES):
        folder = LOCAL / archive
        path = folder / "trace.csv"
        if archive in ARCHIVES:
            manifest = folder / "run.json"
            assert horizontal.digest(manifest) == ARCHIVES[archive]
            run = json.loads(manifest.read_text())
            assert run["status"] == "complete" and horizontal.digest(path) == run["outputs_sha256"][path.name]
        count = 0
        for row in rows(path):
            if int(row["frame"]) != START:
                continue
            ram = bytes.fromhex(row["ram_hex"])
            if (ram[0xE], ram[0x1D], ram[0xCE], ram[0x6D]) != (8, 0, 96, 9):
                continue
            pose = observed(ram)
            if pose.previous_a or pose.motion[2] < 25 or not 2418 * 16 <= pose.x < 2422 * 16:
                continue
            key = pose.x, pose.motion, pose.sides
            cases.setdefault(key, (pose, (archive, row.get("episode_id"))))
            count += 1
        sources[archive] = count
    return list(cases.values()), sources


def phase_starts(anchor, positions):
    for x, force, facing in product(positions, range(0, 256, 4), (1, 2, 3)):
        for running in (False, True):
            motion = (0, force, 40, facing, 1, running, 0)
            pose = anchor._replace(x=x, motion=motion, sides=2)
            yield pose, ("unmeasured", f"x{x / 16:.4f}-f{force}-face{facing}-run{int(running)}")


@lru_cache(maxsize=None)
def forward_bound(speed, length):
    if length == 0:
        return 0
    next_speed = min(40, max(0, speed) + 2)
    return max(next_speed + forward_bound(next_speed, length - 1), 16 + forward_bound(0, length - 1))


def describe(pose, witness):
    (archive, episode), pads = witness
    buttons = ["".join(c if mask & (1 << j) else "." for j, c in enumerate("RLDUTSBA")) for mask in pads]
    return dict(archive=archive, episode=episode, x=pose.x / 16, y=pose.y, speed=pose.motion[0],
                sides=pose.sides, buttons=buttons)


def screen(starts, vary_air):
    frontier = {(pose, hold): (source, b"") for pose, source in starts for hold in range(1, 7)}
    transitions = 0
    history = []
    at_deadline = {}
    earlier = []
    for frame in range(START + 1, END + 1):
        following = {}
        for (pose, hold), (source, pads) in frontier.items():
            grounded = pose.state == 0
            if frame == END:
                masks = (4,) if grounded else (4, 69)
            elif frame <= STEER_END or vary_air and not grounded:
                masks = range(4)
            else:
                masks = GROUND if grounded else (1,)
            for raw in masks:
                pad = raw | (128 if frame <= START + hold else 0)
                after = step(pose, pad)
                transitions += 1
                if frame == END:
                    if (after.y, after.state) == (64, 0):
                        at_deadline.setdefault(after, (source, pads + bytes((pad,))))
                    continue
                if after.y > 96 or after.x + forward_bound(after.motion[0], END - frame) < NEAR:
                    continue
                remaining_hold = hold if frame < START + hold else 0
                following.setdefault((after, remaining_hold), (source, pads + bytes((pad,))))
            if vary_air and 16180 <= frame < END and pose.x + forward_bound(pose.motion[0], 1) >= 2436 * 16:
                for pad in (4,) if grounded else (4, 69):
                    after = step(pose, pad)
                    transitions += 1
                    if (after.y, after.state) == (64, 0) and 2436 <= after.x // 16 <= 2444:
                        earlier.append(dict(frame=frame, **describe(after, (source, pads + bytes((pad,))))))
        assert transitions <= MAX_TRANSITIONS and len(following) <= MAX_STATES, (frame, transitions, len(following))
        frontier = following
        history.append({"frame": frame, "states": len(frontier), "transitions": transitions})
    ranked = sorted(at_deadline, key=lambda p: (p.x, p.motion), reverse=True)
    candidates = [describe(pose, at_deadline[pose]) for pose in ranked if 2436 <= pose.x // 16 <= 2444]
    return dict(distinct_starts=len(starts), transitions=transitions, history=history, deadline_states=len(ranked),
                best=describe(ranked[0], at_deadline[ranked[0]]) if ranked else None,
                qualifying=len(candidates) + len(earlier),
                earlier=earlier[:24], candidates=candidates[:24])


def phase_screen(anchor):
    first, stop, width = 2419 * 16, 2421 * 16 + 6, 5
    partitions = []
    for lo in range(first, stop, width):
        hi = min(lo + width, stop)
        part = screen(list(phase_starts(anchor, range(lo, hi))), True)
        partitions.append(dict(first_x=lo / 16, last_x=(hi - 1) / 16, **part))
        print(f"Checked {lo / 16} through {(hi - 1) / 16}", flush=True)
    best = max((p["best"] for p in partitions if p["best"]), key=lambda result: result["x"])
    return dict(partitions=partitions, best=best,
                **{name: sum(p[name] for p in partitions)
                   for name in ("distinct_starts", "transitions", "qualifying")})


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--vary-air", action="store_true")
    mode.add_argument("--phase-bound", action="store_true")
    args = parser.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    validation = validate()
    starts, sources = wall_starts()
    if args.phase_bound:
        report = phase_screen(starts[0][0])
    else:
        report = screen(starts, args.vary_air)
        assert report["best"] and report["best"]["x"] * 16 >= NEAR, "the existing near miss must remain reachable"
        report["source_counts"] = sources
    report["pinned_matches"] = validation
    output = "phase-bound.json" if args.phase_bound else "vary-air.json" if args.vary_air else "screen.json"
    with (OUT / output).open("x") as stream:
        json.dump(report, stream, indent=2)
        stream.write("\n")
    print(json.dumps({k: report[k] for k in ("pinned_matches", "distinct_starts", "transitions", "best", "qualifying")}, indent=2))
