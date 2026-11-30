#!/usr/bin/env python3
"""Check the first dry rehop from the archived 4-2 Y96 footholds."""

import argparse
from collections import Counter
import json
from pathlib import Path
import sys


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path[:0] = [str(ROOT / "experiments" / name) for name in (
    "E369-four-two-first-tall-pipe-jump", "E378-four-two-ceiling-rebound-gap",
)]
import plant
import refine


release, model, shelf, carry = plant.release, plant.model, plant.shelf, plant.carry
LOCAL = ROOT / "local/experiments/E328"
MOVIE = ROOT / "experiments/E328-four-two-deep-tall-pipe-foot/candidates/deep-foot.fm2"
PARENT = ROOT / "experiments/E326-four-two-early-near-pipe-rebound/candidates/earlier-ledge.fm2"
FIRST, LAST_LAUNCH, LAST_LIP, PACE = 7096, 7104, 7115, 7152
TARGET, MIN_GAP = release.TARGET, 132
SCOUT_BUDGET, CARRY_BUDGET, PER_CARRY = 4_000_000, 4_000_000, 1_000_000
WIDTH = 450_000


def describe(frame, state):
    return dict(frame=frame, x=state.x / 16, y=state.y, camera=state.camera,
                separation=state.x // 16 - state.camera, motion=state.motion,
                ground=state.state == 0, y_speed=state.vy, y_force=state.force,
                y_fraction=state.fraction, sides=state.sides, timer=state.timer)


def plant_record(ram):
    return tuple(ram[addr] for addr in (0x10, 0x17, 0x6F, 0x88, 0xD0, 0x78B, 0x59, 0xA1, 0x09))


def prepare():
    _, _, _, y_before, plant_proof = plant.controls()
    samples, trace = carry.pin_samples(MOVIE, LOCAL / "fceux-deep-foot-001")
    other = release.PREVIOUS / "candidates/under-plant.fm2"
    other_samples, _ = carry.pin_samples(other, release.ARCHIVE / "fceux-under-plant-001")
    assert carry.digest(MOVIE) == "fe532288519b7fbf1415ac50ec834bf26bc046b37ec1e4ff61449fbcc787f218"
    assert all(plant_record(samples[f]) == plant_record(other_samples[f]) for f in range(FIRST, max(samples) + 1))
    assert all(samples[f][0x09] % 2 == (f + 1) % 2 for f in range(FIRST, max(samples) + 1))
    y_before.update({f: samples[f - 1][0xD0] for f in range(FIRST + 1, plant.FIRST)})
    full_terrain = release.terrain(samples[FIRST])
    tiles = {cell: value for cell, value in full_terrain.items() if value in release.TILES}
    assert tiles[(1248, 96)] == 0x12 and tiles[(1248, 112)] == 0x14
    assert tiles[(1232, 96)] == tiles[(1232, 112)] == 0
    shelf.solid = release.solid
    pin = shelf.observed(samples[FIRST])
    assert (pin.x, pin.y, pin.state, pin.camera, pin.timer, pin.sides, *pin.motion[:3]) == (
        19814, 96, 0, 1125, 16, 2, 0, 28, 1,
    )
    checked, control_stop = 0, None
    for f in range(7092, max(samples) + 1):
        prior, actual = shelf.observed(samples[f - 1]), shelf.observed(samples[f])
        control_terrain = release.terrain(samples[f])
        assert all(control_terrain[cell] == tile for cell, tile in tiles.items())
        try:
            predicted = model.move(tiles, prior, samples[f][0x6FC])
        except KeyError as missing:
            cell = missing.args[0]
            assert (f, cell, control_terrain[cell]) == (7109, (1232, 144), 0x5D)
            control_stop = dict(frame=f, cell=cell, tile=control_terrain[cell])
            break
        assert predicted == actual, f
        checked += 1

    folder = LOCAL / "deep-recover-001"
    receipt = carry.load(folder / "run.json")
    archive_hash = carry.digest(folder / "trace.csv")
    assert receipt["status"] == "complete" and receipt["outputs_sha256"]["trace.csv"] == archive_hash
    assert receipt["counters"]["control_replays"] == 1
    assert receipt["hashes_sha256"]["movie"] == carry.digest(PARENT)
    assert receipt["hashes_sha256"]["rom"] == carry.load(ROOT / "toolchain.json")["baseline"]["rom_file_sha256"]
    roots = {pin: MOVIE}
    named, pinned_copy = {}, {}
    pinned_name = Path(carry.load(MOVIE.parents[1] / "evidence.json")["recovery"]["selected"]["path"]).stem
    for name, f, ram in carry.observed(folder):
        if name == pinned_name:
            pinned_copy[f] = ram
        if name == "baseline" or f > FIRST or ram[0xCE] != 96 or ram[0x1D] or not carry.live(ram):
            continue
        assert f == FIRST and plant_record(ram) == plant_record(samples[FIRST])
        state = shelf.observed(ram)
        assert (state.x, state.y, state.camera, state.timer, state.sides) == (pin.x, pin.y, pin.camera, pin.timer, pin.sides)
        assert state.motion[0] == 0 and state.motion[1] in (28, 116, 144, 172) and state.motion[2] in (0, 1)
        assert release.terrain(ram) == full_terrain
        movie = folder / "candidates" / f"{name}.fm2"
        assert carry.digest(movie) == receipt["candidate_sha256"][movie.name]
        roots.setdefault(state, movie)
        named[name] = state
    assert len(named) == 16 and len(roots) == 8 and pinned_copy == samples
    proof = dict(movie_sha256=carry.digest(MOVIE), trace_sha256=trace, archived_trace_sha256=archive_hash,
                 archived_histories=len(named), distinct_roots=len(roots), pinned_movement_controls=checked,
                 control_stop=control_stop,
                 shared_plant_updates=max(samples) - FIRST + 1, live_plant_proof=plant_proof,
                 origins=[dict(movie=str(movie.relative_to(ROOT)), **describe(FIRST, state))
                          for state, movie in roots.items()])
    return pin, roots, tiles, y_before, proof


def next_state(old, pad, frame, tiles, y_before, counts):
    try:
        new = model.move(tiles, old, pad)
    except KeyError:
        counts["outside_terrain"] += 1
        return None
    except model.TerrainChange:
        counts["mutable_contact"] += 1
        return None
    if frame in y_before:
        x, y = plant.incoming_player(old, pad)
        contact = plant.plant_contact(frame, x, y, new.camera, y_before[frame])
        if contact:
            counts["plant_rejections"] += 1
            return None
        if contact is None:
            counts["unclassified_plant"] += 1
    return new


def projection_stats(bound):
    return dict(states=bound.states, reset_checks=bound.reset_checks, limited=bound.limited, fallback=bound.fallback)


def permits(bound, state, frame):
    remaining = PACE - frame
    return (state.x + model.maximum_motion(state.motion[0], remaining) >= TARGET
            and bound.permits(state, remaining, model.camera_possible))


def top_lip(state):
    return state.state == 0 and state.y == 64 and 1236 <= state.x // 16 < 1246


def explicit(pin, tiles, y_before, bound):
    state, observations, counts = pin, [], Counter()
    for frame in range(FIRST + 1, LAST_LIP + 1):
        pad = 194 if frame == 7097 else 192 if frame <= 7099 else 64 if frame <= 7104 else 65
        counts["advances"] += 1
        state = next_state(state, pad, frame, tiles, y_before, counts)
        if state is None:
            break
        position_bound = state.x + model.maximum_motion(state.motion[0], PACE - frame)
        observations.append(dict(describe(frame, state), pad=pad, eligible=permits(bound, state, frame),
                                 position_bound=position_bound / 16))
        if state.state == 0:
            break
    return dict(rows=observations, counts=dict(counts))


def scout(roots, tiles, y_before, bound, allowance):
    active = {(state, None): (movie, b"") for state, movie in roots.items()}
    eligible, counts, landings, layers = {}, Counter(), Counter(), []
    diagnostics, interrupted = {}, None
    for frame in range(FIRST + 1, LAST_LIP + 1):
        following = {}
        for (previous, launch), (movie, path) in active.items():
            for pad in model.options(previous.state == 0):
                if counts["advances"] >= allowance:
                    interrupted = dict(frame=frame, reason="advance limit")
                    break
                counts["advances"] += 1
                new = next_state(previous, pad, frame, tiles, y_before, counts)
                if new is None:
                    continue
                next_launch = frame if launch is None and pad & 128 and not previous.previous_a else launch
                next_path = path + bytes((pad,))
                if next_launch is not None and new.state == 0:
                    landings["west Y64" if top_lip(new) else f"other Y{new.y}"] += 1
                    if top_lip(new):
                        candidate = dict(describe(frame, new), launch=next_launch,
                                         origin=str(movie.relative_to(ROOT)), pads=list(next_path))
                        best = diagnostics.get(frame)
                        if best is None or (new.x, new.motion[0], -new.camera) > (int(best["x"] * 16), best["motion"][0], -best["camera"]):
                            diagnostics[frame] = candidate
                        if permits(bound, new, frame):
                            eligible.setdefault((frame, new), (movie, next_path))
                    continue
                if next_launch is None and (frame >= LAST_LAUNCH or new.state != 0 or new.y != 96):
                    counts["left initial support"] += 1
                    continue
                # With ordinary dry terrain a descending pose below Y68
                # cannot reach the lip before its first landing.
                if next_launch is not None and new.y > 68 and new.vy >= 0:
                    counts["already below lip"] += 1
                    continue
                if not permits(bound, new, frame):
                    counts["joint bound"] += 1
                    continue
                following.setdefault((new, next_launch), (movie, next_path))
                if len(following) > WIDTH:
                    interrupted = dict(frame=frame, reason="layer limit")
                    break
            if interrupted:
                break
        layers.append(dict(frame=frame, states=len(following), advances=counts["advances"]))
        if interrupted or not following:
            break
        active = following
    return eligible, dict(counts=dict(counts), layers=layers, interrupted=interrupted,
                          landings=dict(landings), best_lip_by_frame=list(diagnostics.values()),
                          eligible=len(eligible))


def compare_lip(eligible, tiles, y_before, bound):
    def ordering(item):
        frame, state = item[0]
        allowance = model.maximum_motion(state.motion[0], PACE - frame)
        if not bound.limited:
            allowance = bound.best(PACE - frame, state.x - 16 * state.camera,
                                   max(0, state.motion[0]), max(0, state.timer - 1))
        return state.x + allowance, state.x // 16 - state.camera, -frame

    advances, reports, passed = 0, [], []
    for (start, initial), (movie, prefix) in sorted(eligible.items(), key=ordering, reverse=True)[:4]:
        counts = Counter()
        active, layers, interrupted = {initial: prefix}, [], None
        for frame in range(start + 1, PACE + 1):
            following = {}
            for old, path in active.items():
                for pad in model.options(old.state == 0):
                    if counts["advances"] >= PER_CARRY or advances >= CARRY_BUDGET:
                        interrupted = dict(frame=frame, reason="advance limit")
                        break
                    advances += 1
                    counts["advances"] += 1
                    new = next_state(old, pad, frame, tiles, y_before, counts)
                    if new is None or not permits(bound, new, frame):
                        continue
                    full = path + bytes((pad,))
                    if frame == PACE:
                        if new.motion[0] == 40 and new.x // 16 - new.camera >= MIN_GAP:
                            passed.append(dict(describe(frame, new), origin=str(movie.relative_to(ROOT)), pads=list(full)))
                        continue
                    following.setdefault(new, full)
                    if len(following) > WIDTH:
                        interrupted = dict(frame=frame, reason="layer limit")
                        break
                if interrupted:
                    break
            layers.append(dict(frame=frame, states=len(following)))
            if interrupted or not following:
                break
            active = following
        reports.append(dict(root=describe(start, initial), counts=dict(counts), layers=layers, interrupted=interrupted))
    return dict(roots=reports, excluded_by_root_limit=max(0, len(eligible) - 4), advances=advances, passes=passed)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("controls", "search"))
    args = parser.parse_args()
    pin, roots, tiles, y_before, proof = prepare()
    report = dict(controls=proof)
    if args.stage == "search":
        shelf.TARGET = TARGET
        projection = refine.Projection()
        witness = explicit(pin, tiles, y_before, projection)
        eligible, first = scout(roots, tiles, y_before, projection, SCOUT_BUDGET - witness["counts"]["advances"])
        report.update(witness=witness, first_reland=first, continuation=compare_lip(eligible, tiles, y_before, projection),
                      projection=projection_stats(projection))
    print(json.dumps(report, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
