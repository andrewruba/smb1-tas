#!/usr/bin/env python3
"""Compare archived 4-2 near-pipe body restarts against plant and pace gates."""

import argparse
from collections import Counter, defaultdict
import json
from pathlib import Path
import sys


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "experiments/E388-four-two-tall-pipe-west-lip-rehop"))
import rehop


model, shelf, carry, plant, release = rehop.model, rehop.shelf, rehop.carry, rehop.plant, rehop.release
LOCAL = ROOT / "local/experiments/E130"
SOURCE = ROOT / "experiments/E130-four-two-shelf-descent/candidates"
MOVIE = SOURCE / "near-pipe-interior.fm2"
RUN = SOURCE / "fast-pipe-run.fm2"
FIRST, CLEAR_LAST, PACE = 7062, 7089, rehop.PACE
PLANT_X, CLEAR_X = 1160, 1171
SCOUT_BUDGET, CARRY_BUDGET, PER_CARRY, WIDTH = 4_000_000, 6_000_000, 1_000_000, 120_000
PINS = {
    "movie": "fbd44c4926be0f3497dc798b1e8df58539d99300b80895aadaf2457832b5a8c1",
    "root_trace": "e1564f40530343388c34acff6b161d9a301c5c96954b1c320ecd412537bc8f23",
    "pipe-depth-001": "d28250c5070c9bce7b11d8816fca32d5fd4a4af099652683cae1fb35310a95a0",
    "pipe-exit-running-001": "75e3a6f03f6dccaefbece17715cfbd5761c96dbdf5766a71e36e47c22e72b66b",
}
RB, BOTH = 65, 67
RUN_ID, SKID_ID = "r7063-s0-d0-h0", "r7063-s2-d0-h0"


def stock_terrain(ram):
    return {(x, y): ram[(0x500 if x // 16 % 32 < 16 else 0x5D0) + x // 16 % 16 + y - 32]
            for x in range(1136, 1409, 16) for y in range(32, 209, 16)}


def plant_phase(ram):
    return tuple(ram[address] for address in (0x0F, 0x16, 0x6E, 0x87, 0xCF, 0x78A, 0x58, 0xA0, 0x09))


def archived(name, parent):
    folder = LOCAL / name
    receipt = carry.load(folder / "run.json")
    trace = carry.digest(folder / "trace.csv")
    assert trace == receipt["outputs_sha256"]["trace.csv"] == PINS[name]
    assert receipt["status"] == "complete" and receipt["counters"]["control_replays"] == 1
    assert receipt["hashes_sha256"]["movie"] == carry.digest(parent)
    assert receipt["hashes_sha256"]["rom"] == carry.load(ROOT / "toolchain.json")["baseline"]["rom_file_sha256"]
    return folder, receipt["candidate_sha256"]


def saved_movie(folder, hashes, name):
    movie = folder / "candidates" / f"{name}.fm2"
    assert carry.digest(movie) == hashes[movie.name]
    return movie


def overlaps(frame, x, y, camera, plant_y):
    if frame % 2 == 0:
        return False
    if not 16 <= x - camera <= 224 or not 16 <= PLANT_X - camera <= 224 or not 16 <= y <= 175:
        return None
    return (PLANT_X + 3 <= x + 13 and x + 3 <= PLANT_X + 13
            and plant_y + 14 <= y + 32 and y + 20 <= plant_y + 20)


def checked_motion(history, frames, tiles, height):
    checked, fatal, stopped = 0, None, None
    for frame in frames:
        if frame - 1 not in history or not carry.live(history[frame - 1]):
            continue
        before, current = history[frame - 1], history[frame]
        old, actual = shelf.observed(before), shelf.observed(current)
        pad = current[0x6FC]
        try:
            after = model.move(tiles, old, pad)
        except KeyError as missing:
            stopped = dict(frame=frame, tile=list(missing.args[0]))
            break
        if frame in height:
            x, y = plant.incoming_player(old, pad)
            camera = carry.camera(current)
            assert current[0x09] % 2 == (frame + 1) % 2 and current[0x499] == 1
            assert (current[0x0F], current[0x16], current[0x49A], current[0x3D8]) == (1, 13, 9, 0)
            assert tuple(current[0x4AC:0x4B0]) == plant.box(x - camera, y, (3, 20, 13, 32)), frame
            assert tuple(current[0x4B0:0x4B4]) == plant.box(PLANT_X - camera, height[frame], (3, 14, 13, 20)), frame
            contact = overlaps(frame, x, y, camera, height[frame])
            assert contact is (current[0x0E] == 11), (frame, contact)
            if contact:
                fatal = rehop.describe(frame, actual)
                checked += 1
                break
        assert after == actual, (frame, after, actual)
        checked += 1
    return dict(updates=checked, first_fatal=fatal, limit=stopped)


def prepare():
    pinned, sha = carry.pin_samples(MOVIE, LOCAL / "fceux-near-pipe-interior-001")
    assert carry.digest(MOVIE) == PINS["movie"] and sha == PINS["root_trace"]
    run, run_trace = carry.pin_samples(RUN, LOCAL / "fceux-fast-pipe-run-001")
    assert run[FIRST] == pinned[FIRST]
    root = shelf.observed(pinned[FIRST])
    assert (root.x, root.y, root.state, root.camera, root.sides, root.timer) == (18422, 144, 0, 1034, 1, 16)
    assert root.motion[:5] == (0, 36, 0, 2, 2)
    expected = plant_phase(pinned[FIRST])
    full_terrain = stock_terrain(pinned[FIRST])
    tiles = {cell: tile for cell, tile in full_terrain.items() if tile in release.TILES}
    assert [tiles[x, 160] for x in (1152, 1168)] == [0x12, 0x13]
    assert [tiles[x, 176] for x in (1152, 1168)] == [0x14, 0x15]
    shelf.solid = release.solid

    folder, hashes = archived("pipe-depth-001", SOURCE / "fast-far-floor.fm2")
    roots, root_rows = {root: MOVIE}, 0
    for name, frame, ram in carry.observed(folder):
        if frame != FIRST or name == "baseline" or not carry.live(ram) or ram[0x1D] or ram[0xCE] != 144 or ram[0x490] & 3 != 1:
            continue
        root_rows += 1
        movie = saved_movie(folder, hashes, name)
        assert stock_terrain(ram) == full_terrain and plant_phase(ram) == expected
        roots.setdefault(shelf.observed(ram), movie)
    assert root_rows <= 42

    folder, hashes = archived("pipe-exit-running-001", MOVIE)
    controls = defaultdict(dict)
    for name, frame, ram in carry.observed(folder):
        if name in (RUN_ID, SKID_ID, "baseline"):
            controls[name][frame] = ram
    assert controls["baseline"][FIRST] == pinned[FIRST]
    for name in (RUN_ID, SKID_ID):
        saved_movie(folder, hashes, name)
        assert controls[name][FIRST] == pinned[FIRST]
    assert all(ram == run[frame] for frame, ram in controls[RUN_ID].items())
    assert run[7075][0x700] == 11 and run[7075][0x705] == 108
    assert (controls[SKID_ID][7073][0x700], controls[SKID_ID][7074][0x57]) == (9, 0)
    assert run[7088][0xCF] == 144
    height = {frame: run[frame - 1][0xCF] for frame in range(FIRST + 1, 7094)}
    neutral = checked_motion(pinned, range(FIRST + 1, 7069), tiles, height)
    running = checked_motion(run, range(FIRST + 1, 7094), tiles, height)
    skid = checked_motion(controls[SKID_ID], range(7071, 7094), tiles, height)
    assert skid["first_fatal"]["frame"] == 7089 and running["first_fatal"] is None
    control_clear = next(frame for frame, ram in run.items() if carry.x16(ram) // 16 >= CLEAR_X and carry.live(ram))
    assert control_clear == 7089
    return roots, root, tiles, height, dict(roots=[dict(rehop.describe(FIRST, state), movie=str(movie.relative_to(ROOT)))
                                                  for state, movie in roots.items()], native_root_rows=root_rows,
                                          phase_count=1, pinned_trace_sha256=sha, running_trace_sha256=run_trace,
                                          running_clearance=rehop.describe(control_clear, shelf.observed(run[control_clear])),
                                          checks=dict(neutral=neutral, running=running, early_skid=skid), pins=PINS)


def next_state(state, pad, frame, tiles, height, counts):
    try:
        upcoming = model.move(tiles, state, pad)
    except KeyError:
        counts["outside terrain"] += 1
        return None
    except model.TerrainChange:
        counts["mutable terrain"] += 1
        return None
    if frame in height:
        x, y = plant.incoming_player(state, pad)
        result = overlaps(frame, x, y, upcoming.camera, height[frame])
        if result:
            counts["plant overlap"] += 1
            return None
        if result is None:
            counts["unclassified plant"] += 1
    return upcoming


def explicit(root, tiles, height, projection):
    counts, rows = Counter(), []
    state = root
    for frame in range(FIRST + 1, CLEAR_LAST + 1):
        pad = BOTH if 7076 <= frame <= 7087 else RB
        counts["advances"] += 1
        state = next_state(state, pad, frame, tiles, height, counts)
        if state is None:
            rows.append(dict(frame=frame, pad=pad, stopped=True))
            break
        favorable = (state.x + model.maximum_motion(state.motion[0], PACE - frame)) / 16
        rows.append(dict(rehop.describe(frame, state), pad=pad, position_bound=favorable,
                         joint=rehop.permits(projection, state, frame)))
        if state.x // 16 >= CLEAR_X:
            break
    return dict(counts=dict(counts), rows=rows)


def search(roots, tiles, height, projection, allowance):
    active = {state: (movie, b"") for state, movie in roots.items()}
    layer_log, counts, interrupted, qualified = [], Counter(), None, {}
    for frame in range(FIRST + 1, CLEAR_LAST + 1):
        following = {}
        for state, (movie, path) in active.items():
            for pad in model.GROUND:
                if counts["advances"] >= allowance:
                    interrupted = dict(frame=frame, reason="advance limit")
                    break
                counts["advances"] += 1
                change = next_state(state, pad, frame, tiles, height, counts)
                if change is None:
                    continue
                if change.state != 0 or change.y != 144:
                    counts["leaves initial support"] += 1
                    continue
                cleared = change.x // 16 >= CLEAR_X
                if cleared:
                    counts["east clearance"] += 1
                if not rehop.permits(projection, change, frame):
                    counts["joint rejection"] += 1
                    continue
                next_path = path + bytes((pad,))
                if cleared:
                    qualified.setdefault((frame, change), (movie, next_path))
                    continue
                following.setdefault(change, (movie, next_path))
                if len(following) > WIDTH:
                    interrupted = dict(frame=frame, reason="layer limit")
                    break
            if interrupted:
                break
        layer_log.append(dict(frame=frame, cumulative=counts["advances"], retained=len(following)))
        if interrupted or not following:
            break
        active = following
    return qualified, dict(counts=dict(counts), layers=layer_log, interrupted=interrupted, eligible=len(qualified))


def carry_qualified(qualified, tiles, height, projection):
    def priority(key):
        frame, state = key
        remaining = PACE - frame
        if projection.limited:
            bound = model.maximum_motion(state.motion[0], remaining)
        else:
            bound = projection.best(remaining, state.x - 16 * state.camera,
                                    max(0, state.motion[0]), max(0, state.timer - 1))
        return state.x + bound, state.x // 16 - state.camera, -frame

    total, rows, passing = 0, [], []
    for root_key in sorted(qualified, key=priority, reverse=True)[:6]:
        start, initial = root_key
        movie, prefix = qualified[root_key]
        active, log, counts, stopped = {initial: prefix}, [], Counter(), None
        for frame in range(start + 1, PACE + 1):
            following = {}
            for previous, path in active.items():
                for pad in model.options(previous.state == 0):
                    if total >= CARRY_BUDGET or counts["advances"] >= PER_CARRY:
                        stopped = dict(frame=frame, reason="advance limit")
                        break
                    total += 1
                    counts["advances"] += 1
                    change = next_state(previous, pad, frame, tiles, height, counts)
                    if change is None or not rehop.permits(projection, change, frame):
                        continue
                    next_path = path + bytes((pad,))
                    if frame == PACE:
                        if change.x >= rehop.TARGET and change.motion[0] == 40 and change.x // 16 - change.camera >= 132:
                            passing.append(dict(rehop.describe(frame, change), movie=str(movie.relative_to(ROOT)),
                                                pads=list(next_path)))
                        continue
                    following.setdefault(change, next_path)
                    if len(following) > WIDTH:
                        stopped = dict(frame=frame, reason="layer limit")
                        break
                if stopped:
                    break
            log.append(dict(frame=frame, retained=len(following), cumulative=counts["advances"]))
            if stopped or not following:
                break
            active = following
        rows.append(dict(root=rehop.describe(start, initial), counts=dict(counts), limit=stopped, layers=log))
    return dict(comparisons=rows, passed=passing, advances=total, omitted=max(0, len(qualified) - 6))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("check", "search"))
    args = parser.parse_args()
    roots, root, tiles, heights, controls = prepare()
    report = dict(controls=controls)
    if args.stage == "search":
        projection = rehop.refine.Projection()
        shelf.TARGET = rehop.TARGET
        witness = explicit(root, tiles, heights, projection)
        good, scout = search(roots, tiles, heights, projection, SCOUT_BUDGET - witness["counts"]["advances"])
        final = carry_qualified(good, tiles, heights, projection)
        report.update(witness=witness, scout=scout, carry=final, projection=rehop.projection_stats(projection))
    print(json.dumps(report, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
