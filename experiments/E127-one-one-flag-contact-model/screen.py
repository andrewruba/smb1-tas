#!/usr/bin/env python3
"""Enumerate stock NES player movement at the 1-1 flag base."""

import argparse
from collections import Counter
import csv
from dataclasses import dataclass, replace
from functools import cache
from hashlib import file_digest
import json
from pathlib import Path
import sys


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = ROOT / "local/experiments/E127"
DATA = ROOT / "local/experiments/E116"
sys.path.insert(0, str(ROOT / "experiments/E047-flag-moving-direction/delayed-wait"))
from model import S as Horizontal, extract, motion, tile, walk  # noqa: E402


BRANCH, LAST = 1280, 1289
MAX_STATES, MAX_TRANSITIONS = 600_000, 8_000_000
LABELS = ("stock", "quarter", "combined", "combined-force")


@dataclass(frozen=True)
class Pose:
    movement: Horizontal
    y: int
    y_speed: int
    y_force: int
    y_fraction: int
    gravity: int
    fall_force: int
    origin_y: int
    previous_a: bool


def signed(byte):
    return byte if byte < 128 else byte - 256


def pose(ram):
    assert ram[0xB5] == 1 and ram[0x754] == 1
    assert ram[0x400] % 16 == 0
    return Pose(extract(ram), ram[0xCE], signed(ram[0x9F]), ram[0x433], ram[0x416],
                ram[0x709], ram[0x70A], ram[0x708], bool(ram[0x0D] & 128))


def jump_profile(cached):
    if cached >= 25:
        return -5, 40, 144
    if cached >= 16:
        return -4, 30, 96
    return -4, 32, 112


def move_y(y, speed, force, fraction, gravity):
    whole, fraction = divmod(fraction + force, 256)
    y = (y + speed + whole) & 255
    speed_change, force = divmod(force + gravity, 256)
    speed += speed_change
    if speed >= 4 and force >= 128:
        speed, force = 4, 0
    return y, speed, force, fraction


def airborne(p, pad, launch):
    h = p.movement
    pressing_a = bool(pad & 128)
    if launch:
        speed, gravity, fall_force = jump_profile(h.cache)
        if pad & 4 and pad & 3:
            pad &= ~15
        h = replace(h, state=1)
        p = replace(p, y_speed=speed, y_force=0, y_fraction=0, gravity=gravity,
                    fall_force=fall_force, origin_y=p.y)
    falling = (h.state == 2 or p.y_speed >= 0 or
               (not (pressing_a and p.previous_a) and ((p.origin_y - p.y) & 255) >= 1))
    gravity = p.fall_force if falling else p.gravity
    y, speed, force, fraction = move_y(p.y, p.y_speed, p.y_force, p.y_fraction, gravity)
    return Pose(motion(h, pad), y, speed, force, fraction, gravity, p.fall_force, p.origin_y, pressing_a)


def impede(h, direction):
    if direction == 1:
        stopped = h.speed >= 0
        return replace(h, x16=h.x16 - 16 * stopped, speed=0 if stopped else h.speed, collision=h.collision & 254)
    stopped = h.speed <= 0
    return replace(h, x16=h.x16 + 16 * stopped, speed=0 if stopped else h.speed, collision=h.collision & 253)


def contact(p):
    h = p.movement
    h = replace(h, collision=255, state=2 if h.state == 0 else h.state)
    x = h.x16 // 16
    y, speed, force = p.y, p.y_speed, p.y_force
    if speed < 0 and y >= 16 and y % 16 >= 4 and tile(x + 8, y + 18):
        speed = 1
    foot = tile(x + 3, y + 32) or tile(x + 12, y + 32)
    if y < 207 and speed >= 0 and foot and foot not in (0x24, 0x25):
        if y % 16 >= 5:
            return replace(p, movement=impede(h, h.moving), y_speed=speed), 8
        y &= 240
        speed = force = 0
        h = replace(h, state=0)
    engine = 8
    for offset, direction in ((2, 2), (13, 1)):
        metatile = tile(x + offset, y + 24)
        if not metatile:
            continue
        if metatile in (0x24, 0x25):
            if 6 <= x % 16 < 10:
                h = replace(h, x16=3161 * 16 + h.x16 % 16, speed=0, force=0, facing=1, state=3)
                engine = 5 if y >= 162 else 4
        else:
            h = impede(h, direction)
        break
    return replace(p, movement=h, y=y, y_speed=speed, y_force=force), engine


def step(p, pad):
    ground = p.movement.state == 0
    launch = ground and bool(pad & 128) and not p.previous_a
    if ground and not launch:
        moved = replace(p, movement=motion(p.movement, pad), previous_a=bool(pad & 128))
    else:
        moved = airborne(p, pad, launch)
    return contact(moved)


def rows(path):
    with path.open(newline="") as stream:
        yield from csv.DictReader(stream)


def digest(path):
    with path.open("rb") as stream:
        return file_digest(stream, "sha256").hexdigest()


def anchors():
    out = {}
    counts = Counter()
    for label in (*LABELS, "fceux-early-floor", "fceux-faster-approach"):
        folder = DATA / f"{label}-001"
        trace = folder / "trace.csv"
        independent = label.startswith("fceux-")
        if independent:
            run = json.loads((folder / "validation.json").read_text())
            runtime = json.loads((ROOT / "toolchain.json").read_text())
            assert run["hashes"]["emulator"] == runtime["fceux"]["binary_sha256"]
            assert run["hashes"]["rom"] == runtime["baseline"]["rom_file_sha256"]
            expected = run["trace_sha256"]
        else:
            run = json.loads((folder / "run.json").read_text())
            assert run["counters"]["control_replays"] == 1
            expected = run["outputs_sha256"]["trace.csv"]
        assert run["status"] == "complete" and digest(trace) == expected
        checkpoints = {}
        for row in rows(trace):
            frame = int(row["frame"])
            if not BRANCH <= frame <= LAST:
                continue
            trial = row.get("episode_id", label)
            ram = bytes.fromhex(row["ram_hex"])
            if frame == BRANCH:
                assert (ram[0x0E], ram[0x787], ram[0x1B], ram[0x706]) == (8, 8, 48, 1)
                assert tuple(ram[0x7F8:0x7FB]) == (3, 7, 0)
                start = pose(ram)
                if independent:
                    assert start in out
                else:
                    out.setdefault(start, (label, trial))
            previous = checkpoints.get(trial)
            checkpoints[trial] = ram
            if previous is None or previous[0x0E] != 8:
                continue
            expected, engine = step(pose(previous), ram[0x6FC])
            assert engine == ram[0x0E], (label, trial, frame, "engine", engine, ram[0x0E])
            assert expected == pose(ram), (label, trial, frame, expected, pose(ram))
            counts[label] += 1
    return out, counts


@cache
def choices(grounded):
    if not grounded:
        return tuple(a | lr for a in (0, 128) for lr in range(4))
    distinct = {}
    for base in (0, 4, 8, 12, 64, 68, 72, 76, 128, 132, 136, 140, 192, 196, 200, 204):
        for lr in range(4):
            pad = base | lr
            effective = 0 if pad & 4 and lr else lr
            distinct.setdefault((lr, effective, bool(pad & 127), pad & 192), pad)
    return tuple(distinct.values())


@cache
def castle_position(fraction, moving, running, cached):
    h = Horizontal(3161 * 16 + fraction, speed=0, force=0, cache=cached, moving=moving,
                   state=3, running=running)
    return walk(h)[-1].x16 / 16


def summarize(frame, p, root, masks):
    h = p.movement
    fraction = h.x16 % 16
    castle = castle_position(fraction, h.moving, h.running, h.cache)
    return dict(frame=frame, y=p.y, x=h.x16 / 16, fraction_ticks=fraction, moving=h.moving,
                running=h.running, cached_speed=h.cache, projected_castle_x=castle, root=root, pads=list(masks))


@cache
def can_rise(state, y, speed, force, fraction, gravity, fall_force, origin, previous_a, profile, remaining):
    """Check the rising height band within the final one or two updates."""
    if state == 0:
        if previous_a or remaining == 1:
            return False
        speed, gravity, fall_force = profile
        origin, force, fraction = y, 0, 0
        buttons = (True,)
    else:
        buttons = (False, True)
    for pressing_a in buttons:
        falling = (state == 2 or speed >= 0 or
                   (not (pressing_a and previous_a) and ((origin - y) & 255) >= 1))
        next_gravity = fall_force if falling else gravity
        next_y, next_speed, next_force, next_fraction = move_y(y, speed, force, fraction, next_gravity)
        if 162 <= next_y <= 167 and next_speed < 0:
            return True
        if remaining == 2 and can_rise(1 if state == 0 else state, next_y, next_speed, next_force,
                                      next_fraction, next_gravity, fall_force, origin, pressing_a, profile, 1):
            return True
    return False


def search(initial, branch=BRANCH):
    frontier = {state: (root, b"") for state, root in initial.items()}
    counts, leaders, witnesses, transitions = [], {}, [], 0
    for frame in range(branch + 1, LAST + 1):
        next_states = {}
        contacts = Counter()
        for p, (root, masks) in frontier.items():
            for pad in choices(p.movement.state == 0):
                after, engine = step(p, pad)
                transitions += 1
                if engine == 8:
                    remaining = LAST - frame
                    if remaining == 0 or after.movement.x16 + 40 * remaining < 3158 * 16:
                        continue
                    move = after.movement
                    if remaining <= 2 and not can_rise(move.state, after.y, after.y_speed, after.y_force,
                                                        after.y_fraction, after.gravity, after.fall_force,
                                                        after.origin_y, after.previous_a, jump_profile(move.cache),
                                                        remaining):
                        continue
                    next_states.setdefault(after, (root, masks + bytes((pad,))))
                elif engine == 5:
                    h = after.movement
                    key = (frame, after.y, h.moving, h.running, h.cache)
                    contacts[key] += 1
                    previous = leaders.get(key)
                    if previous is None or h.x16 > round(previous["x"] * 16):
                        leaders[key] = summarize(frame, after, root, masks + bytes((pad,)))
        assert len(next_states) <= MAX_STATES and transitions <= MAX_TRANSITIONS, (frame, len(next_states), transitions)
        counts.append(dict(frame=frame, states=len(next_states), direct_contacts=sum(contacts.values())))
        frontier = next_states
    for item in leaders.values():
        if item["frame"] <= 1287 or item["y"] != 164 or item["projected_castle_x"] >= 3267:
            witnesses.append(item)
    return dict(initial_states=len(initial), transitions=transitions, layers=counts,
                direct_contact_leaders=list(leaders.values()), witnesses=witnesses)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--advanced-floor", action="store_true")
    args = parser.parse_args()
    if args.advanced_floor:
        branch = 1284
        folder = OUT / "fceux-advanced-floor-001"
        run = json.loads((folder / "validation.json").read_text())
        assert run["status"] == "complete" and digest(folder / "trace.csv") == run["trace_sha256"]
        runtime = json.loads((ROOT / "toolchain.json").read_text())
        assert run["hashes"]["emulator"] == runtime["fceux"]["binary_sha256"]
        assert run["hashes"]["rom"] == runtime["baseline"]["rom_file_sha256"]
        movie = HERE / "candidates/advanced-flag-floor.fm2"
        assert digest(movie) == run["hashes"]["movie"]
        frames = {int(r["frame"]): bytes.fromhex(r["ram_hex"]) for r in rows(folder / "trace.csv")
                  if branch <= int(r["frame"]) <= LAST}
        start = pose(frames[branch])
        assert (start.movement.x16, start.y, start.movement.moving) == (50519, 176, 1)
        for frame in range(branch + 1, LAST + 1):
            before, after = frames[frame - 1], frames[frame]
            assert before[0x0E] == 8 and step(pose(before), after[0x6FC]) == (pose(after), after[0x0E]), frame
        initial = {start: ("advanced-floor", "f22-floorTrue-jumpTrue")}
        validated = {"fceux-advanced-floor": LAST - branch}
    else:
        branch = BRANCH
        initial, validated = anchors()
    result = search(initial, branch)
    print(json.dumps(dict(validated_updates=dict(validated), **result), indent=2))


if __name__ == "__main__":
    main()
