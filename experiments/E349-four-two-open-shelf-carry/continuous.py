#!/usr/bin/env python3
"""Search the actual first 4-2 shelf and carry from pinned floor states."""

import argparse
from concurrent.futures import ProcessPoolExecutor
from functools import cache
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "experiments/E333-four-two-coupled-low-force-restart"))
import restart as shelf

sys.path.insert(0, str(ROOT / "experiments/E339-four-two-wider-shelf-steering"))
import steering as previous_search

OUT = ROOT / "local/experiments/E349"
BRANCH, END = shelf.START, shelf.CHECK
WIDTH, ADVANCES = 300_000, 8_000_000
AIR = (0, 1, 2, 3)
GROUND = shelf.horizontal.RAW_MASKS
WITNESSES = {
    "best-held-camera": "E339-four-two-wider-shelf-steering",
    "best-pace": "E339-four-two-wider-shelf-steering",
}


class TerrainChange(Exception):
    pass


def move(terrain, state, mask):
    grounded = state.state == 0
    pressing = bool(mask & 128)
    launches = grounded and pressing and not state.previous_a
    if launches or (state.state == 1 and state.vy < 0):
        if launches:
            speed = -5 if state.motion[2] >= 25 else -4
            force, fraction = 0, 0
            gravity = 40 if state.motion[2] >= 25 else 30 if state.motion[2] >= 16 else 32
        else:
            speed, force, fraction = state.vy, state.force, state.fraction
            gravity = state.gravity if pressing and state.previous_a else state.fall
        y = state.y + speed + (force + fraction) // 256
        if speed + (gravity + force) // 256 < 0 and y % 16 >= 4:
            motion = shelf.steer(state.motion, mask & 127, grounded, launches, state.sides)
            x = (state.x + motion[0]) // 16
            if terrain[(x + 8) & ~15, (y + 18) & ~15] in (0x52, 0x54, 0x5A):
                raise TerrainChange
    return shelf.move(terrain, state, mask)


def control_specs():
    for label, (movie, folder) in shelf.ROOTS.items():
        root, (saved, checksum) = shelf.seed(label)
        yield label, root, saved, checksum
    for label, experiment in WITNESSES.items():
        movie = ROOT / "experiments" / experiment / "candidates" / f"{label}.fm2"
        trace = ROOT / "local/experiments/E339" / f"pinned-{label}"
        saved, checksum = shelf.carry.pin_samples(movie, trace)
        yield label, movie, saved, checksum


def controls():
    roots, receipt = {}, {}
    for label, movie, samples, digest in control_specs():
        ram = samples[BRANCH]
        state, terrain = shelf.observed(ram), shelf.terrain(ram)
        terrain = {cell: tile for cell, tile in terrain.items() if tile in (0, 0x52, 0x54, 0x5A)}
        verified, stop = 0, None
        before = state
        for frame in range(BRANCH + 1, END + 1):
            if frame not in samples:
                stop = dict(frame=frame, reason="observation window ends")
                break
            raw = samples[frame]
            assert (raw[0x0e], raw[0xb5], raw[0x754], raw[0x704], raw[0x3a1], raw[0x723]) == (8, 1, 1, 0, 0, 0)
            try:
                predicted = move(terrain, before, raw[0x6fc])
            except TerrainChange:
                stop = dict(frame=frame, reason="head hits a mutable block")
                break
            except KeyError:
                stop = dict(frame=frame, reason="outside loaded model tiles")
                break
            actual = shelf.observed(raw)
            if predicted != actual:
                stop = dict(frame=frame, reason="movement differs",
                            expected=list(predicted), actual=list(actual))
                break
            verified += 1
            before = actual
        if label in shelf.ROOTS:
            roots[label] = movie, state, terrain
        receipt[label] = dict(updates=verified, reason=stop, trace_sha256=digest,
                              movie_sha256=shelf.carry.digest(movie))
    assert receipt["best-held-camera"]["updates"] == END - BRANCH
    return roots, receipt


@cache
def maximum_motion(speed, remaining):
    return sum(max(16, min(40, max(0, speed) + 2 * update)) for update in range(1, remaining + 1))


def camera_possible(change, remaining):
    current_hold = min(remaining, max(0, change.timer - 1))
    furthest = change.x + maximum_motion(change.motion[0], current_hold)
    if furthest // 16 - change.camera >= shelf.SEPARATION:
        return True
    # Even granting cap movement and an eastward pixel on a future
    # reset, the route still needs 20 updates to reach raw speed 40.
    return remaining >= 21 and change.x + 56 + maximum_motion(0, remaining - 1) >= shelf.TARGET


@cache
def options(grounded):
    masks = GROUND if grounded else AIR
    return tuple(masks) + tuple(raw | 128 for raw in masks)


def position_summary(frame, state):
    return dict(frame=frame, x=state.x / 16, y=state.y, camera=state.camera,
                gap=state.x // 16 - state.camera, speed=state.motion[0],
                force=state.motion[1], timer=state.timer, cached=state.motion[2])


def compare(label, state, terrain, limit=ADVANCES, joint=False):
    active = {state: b""}
    advances = outside = changed_tiles = pruned = camera_pruned = 0
    layers, limited = [], None
    best_by_gap = {}
    complete = False
    for frame in range(BRANCH + 1, END + 1):
        upcoming, layered_advances = {}, 0
        for previous, path in active.items():
            for pad in options(previous.state == 0):
                if advances >= limit:
                    limited = dict(frame=frame, reason="advance limit")
                    break
                advances += 1
                layered_advances += 1
                try:
                    change = move(terrain, previous, pad)
                except TerrainChange:
                    changed_tiles += 1
                    continue
                except KeyError:
                    outside += 1
                    continue
                if change.x + maximum_motion(change.motion[0], END - frame) < shelf.TARGET:
                    pruned += 1
                    continue
                if joint and not camera_possible(change, END - frame):
                    camera_pruned += 1
                    continue
                if frame == END:
                    gap = change.x // 16 - change.camera
                    position = gap, change.motion[0] == 40
                    earlier = best_by_gap.get(position)
                    if earlier is None or (change.x, change.motion[0]) > (earlier[0].x, earlier[0].motion[0]):
                        best_by_gap[position] = change, path + bytes((pad,))
                else:
                    upcoming.setdefault(change, path + bytes((pad,)))
                    if len(upcoming) > WIDTH:
                        limited = dict(frame=frame, reason="layer limit")
                        break
            if limited:
                break
        layers.append(dict(frame=frame, expansions=layered_advances, states=len(upcoming)))
        if limited:
            break
        active = upcoming
        if not active or frame == END:
            complete = True
            break
    endpoints = [{"root": label, **position_summary(END, state), "pads": list(path)}
                 for gap, (state, path) in sorted(best_by_gap.items(), reverse=True)]
    matching = [row for row in endpoints if row["gap"] >= shelf.SEPARATION and row["speed"] == 40]
    return dict(root=label, complete=complete, interrupted=limited, advances=advances,
                outside_terrain=outside, mutable_head_contact=changed_tiles, pace_pruned=pruned, layers=layers,
                camera_pruned=camera_pruned, endpoint_by_gap=endpoints, qualifying=matching)


def expand(roots):
    movies, phases, _, proof = previous_search.controls()
    result = {"speed": roots["speed"]}
    used = {roots[name][1] for name in shelf.ROOTS}
    for name, (state, terrain) in phases.items():
        if state in used:
            continue
        result[name] = movies[name], state, {cell: tile for cell, tile in terrain.items()
                                             if tile in (0, 0x52, 0x54, 0x5A)}
        used.add(state)
    return result, dict(known_launches=proof["launch_updates_checked"],
                        phase_trace_sha256=proof["floor_trace_sha256"])


def report(validation):
    merged = {}
    for label, file in (("first", "screen.json"), ("joint", "joint.json")):
        raw = json.loads((OUT / file).read_text())
        assert raw["controls"] == validation
        for row in raw["roots"].values():
            row.setdefault("camera_pruned", 0)
            layers = row.pop("layers")
            row["last_layer"] = layers[-1]
            row["peak"] = max(layer["states"] for layer in layers)
        merged[label] = raw
    return merged


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("check", "screen", "joint", "report"))
    parser.add_argument("--jobs", default=2, type=int)
    args = parser.parse_args()
    roots, validation = controls()
    if args.stage == "report":
        print(json.dumps(report(validation), indent=2))
        return
    proof = dict(controls=validation)
    if args.stage in ("screen", "joint"):
        if args.stage == "joint":
            roots, proof["phases"] = expand(roots)
        with ProcessPoolExecutor(max_workers=args.jobs) as pool:
            jobs = {name: pool.submit(compare, name, state, tiles,
                                     ADVANCES if args.stage == "screen" or name == "speed" else 4_000_000,
                                     args.stage == "joint")
                    for name, (_, state, tiles) in roots.items()}
            proof["roots"] = {name: future.result() for name, future in jobs.items()}
    print(json.dumps(proof, indent=2))


if __name__ == "__main__":
    main()
