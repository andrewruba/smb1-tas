#!/usr/bin/env python3
"""Compare ordinary dry movement from the recorded early tall-pipe support."""

import argparse
from concurrent.futures import ProcessPoolExecutor
from itertools import product
import json
from pathlib import Path
import sys


ROOT = Path(__file__).resolve().parents[2]
PREVIOUS = ROOT / "experiments/E327-four-two-earlier-tall-pipe-body"
ARCHIVE = ROOT / "local/experiments/E327"
OUT = ROOT / "local/experiments/E367"
sys.path.insert(0, str(ROOT / "experiments/E349-four-two-open-shelf-carry"))
import continuous as model


shelf, carry = model.shelf, model.shelf.carry
START, END, TARGET = 7100, 7152, 21386
WIDTH, ADVANCES = 450_000, 12_000_000
TILES = {0, 0x10, 0x11, 0x12, 0x13, 0x14, 0x15, 0x52, 0x54}
LABELS = ("early-body", "under-plant")


def terrain(ram):
    return {
        (x, y): ram[(0x500 if x // 16 % 32 < 16 else 0x5D0) + x // 16 % 16 + y - 32]
        for x, y in product(range(1200, 1393, 16), range(32, 209, 16))
    }


def solid(tiles, x, y):
    return tiles[x & ~15, y & ~15] != 0


def measure(label):
    movie = PREVIOUS / "candidates" / f"{label}.fm2"
    rows, trace = carry.pin_samples(movie, ARCHIVE / f"fceux-{label}-001")
    first = rows[START]
    root = shelf.observed(first)
    assert (root.x, root.y, root.state, root.camera, root.timer) == (19958, 80, 0, 1130, 16)
    raw_tiles = terrain(first)
    tiles = {cell: tile for cell, tile in raw_tiles.items() if tile in TILES}
    assert tuple(tiles[x, 96] for x in (1248, 1264)) == (0x12, 0x13)
    assert tuple(tiles[x, 112] for x in (1248, 1264)) == (0x14, 0x15)
    before = root
    matched = 0
    stopped = None
    for frame in range(START + 1, max(rows) + 1):
        actual = rows[frame]
        if not carry.live(actual):
            stopped = dict(frame=frame, reason="gameplay state changes")
            break
        saved_tiles = terrain(actual)
        if any(saved_tiles[cell] != tile for cell, tile in tiles.items()):
            stopped = dict(frame=frame, reason="terrain changes")
            break
        try:
            estimate = model.move(tiles, before, actual[0x6FC])
        except model.TerrainChange:
            stopped = dict(frame=frame, reason="mutable head contact")
            break
        except KeyError as missed:
            cell = missed.args[0]
            stopped = dict(frame=frame, reason="unsupported tile", cell=list(cell), tile=raw_tiles.get(cell))
            break
        before = shelf.observed(actual)
        assert estimate == before, (label, frame, estimate, before)
        matched += 1
    proof = dict(movie=str(movie.relative_to(ROOT)), movie_sha256=carry.digest(movie), trace_sha256=trace,
                 matched_updates=matched, control_stop=stopped, root=carry.pose(START, first),
                 unmodeled_tiles=[dict(cell=list(cell), tile=tile) for cell, tile in raw_tiles.items() if tile not in TILES])
    return (root, tiles), proof


def starting_states():
    shelf.solid = solid
    sources = {}
    checked = {}
    used = set()
    for label in LABELS:
        (root, tiles), checked[label] = measure(label)
        key = root, tuple(tiles.items())
        if key not in used:
            sources[label] = root, tiles
            used.add(key)
    return sources, checked


def compare(label, root, tiles):
    model.BRANCH, model.END = START, END
    model.WIDTH = WIDTH
    shelf.TARGET = TARGET
    shelf.solid = solid
    return model.compare(label, root, tiles, limit=ADVANCES, joint=True)


def grounded_release(label, root, tiles):
    shelf.TARGET = TARGET
    shelf.solid = solid
    active = {(root, False): b""}
    advances = outside = mutable = excluded = 0
    layers = []
    best_release = None
    final = {}
    interruption = None
    for frame in range(START + 1, END + 1):
        next_states = {}
        release_count = 0
        remaining = END - frame
        for (old, released), prefix in active.items():
            pads = model.options(old.state == 0) if released else model.GROUND
            for pad in pads:
                if advances >= ADVANCES:
                    interruption = dict(frame=frame, reason="advance limit")
                    break
                advances += 1
                try:
                    current = model.move(tiles, old, pad)
                except model.TerrainChange:
                    mutable += 1
                    continue
                except KeyError:
                    outside += 1
                    continue
                if not released and current.state != 0:
                    if current.x < 1277 * 16 or current.y != 80:
                        excluded += 1
                        continue
                    east_exit = True
                else:
                    east_exit = released
                ceiling = current.x + model.maximum_motion(current.motion[0], remaining)
                if ceiling < TARGET or not model.camera_possible(current, remaining):
                    continue
                history = prefix + bytes((pad,))
                if east_exit and not released:
                    release_count += 1
                    position = model.position_summary(frame, current)
                    rank = (position["gap"], ceiling, -frame)
                    if best_release is None or rank > best_release[0]:
                        best_release = rank, dict(position, pace_ceiling=ceiling / 16)
                if frame != END:
                    next_states.setdefault((current, east_exit), history)
                elif east_exit and current.x // 16 - current.camera >= shelf.SEPARATION and current.motion[0] == 40:
                    final.setdefault(current, dict(model.position_summary(frame, current), pads=list(history)))
                if len(next_states) > WIDTH:
                    interruption = dict(frame=frame, reason="layer limit")
                    break
            if interruption:
                break
        layers.append(dict(frame=frame, states=len(next_states), qualifying_east_exits=release_count))
        if interruption or not next_states:
            break
        active = next_states
    qualifying = sorted(final.values(), key=lambda row: (row["camera"], -row["x"]))
    return dict(root=label, interrupted=interruption, advances=advances, outside_terrain=outside,
                mutable_head_contact=mutable, excluded_other_exit=excluded, layers=layers,
                strongest_east_exit=best_release[1] if best_release else None,
                qualifying_count=len(qualifying), qualifying=qualifying[:4])


def compact(saved):
    for result in saved["results"].values():
        layers = result.pop("layers")
        result.update(last_layer=layers[-1], peak=max(layer["states"] for layer in layers))
    return saved


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("check", "screen", "ground", "report"))
    args = parser.parse_args()
    starts, controls = starting_states()
    if args.stage == "check":
        print(json.dumps(controls, indent=2))
        return
    if args.stage == "report":
        reports = {}
        for label in ("screen", "ground"):
            saved = carry.load(OUT / f"{label}.json")
            assert saved["controls"] == controls
            reports[label] = compact(saved)["results"]
        print(json.dumps(dict(controls=controls, **reports), indent=2))
        return
    compare_start = compare if args.stage == "screen" else grounded_release
    with ProcessPoolExecutor(max_workers=len(starts)) as pool:
        jobs = {label: pool.submit(compare_start, label, state, tiles) for label, (state, tiles) in starts.items()}
        results = {label: job.result() for label, job in jobs.items()}
    print(json.dumps(dict(controls=controls, results=results), indent=2))


if __name__ == "__main__":
    main()
