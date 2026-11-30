#!/usr/bin/env python3
"""Recover NES controller paths through the tied first 4-2 brick contacts."""

import argparse
from dataclasses import replace
from functools import cache
from itertools import product
import json
from pathlib import Path
import sys


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
LOCAL = ROOT / "local/experiments"
OUT = LOCAL / "E439"
E359 = HERE.parent / "E359-four-two-earlier-corner-steering"
sys.path[:0] = [str(E359), str(HERE.parent / "E316-four-two-low-corner-recovery")]
import steer
import recover


jump, corner, phases = steer.jump, steer.corner, steer.phases
FLOOR, END = 6796, 6843
EARLY = HERE.parent / "E318-four-two-early-charged-wall-jump/candidates/early-wall-jump.fm2"
SPEED = HERE.parent / "E294-four-two-low-force-wall-recovery/candidates/recovery.fm2"
recover.OUT = OUT
recover.LIMITS = dict(floors=15_000, carries=45_000)


def load(path):
    return json.loads(path.read_text())


def write(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, indent=2, sort_keys=True) + "\n")


@cache
def directional_steps(pose, pad):
    result = []
    for direction in range(4):
        moved = corner.hold.contact.relative_motion(pose, pad | direction)
        result.append((direction, moved.x16, moved.speed,
                       replace(moved, x16=0, collision=255), replace(moved, x16=0, collision=253),
                       replace(moved, x16=0)))
    return result


def tied_paths(launches, arc, terrain, tiles, allowed, limits):
    active = {(pose.x16, replace(pose, x16=0, state=1), camera): (force, prep, b"")
              for (pose, camera), (force, prep) in launches.items()}
    layers, ties = [], []
    for frame, vertical in arc.items():
        pad = 64 | (128 if frame < steer.LAUNCH + steer.HOLD else 0)
        frame_tiles = terrain.get(frame, tiles)
        hits = {x: jump.contact_class(frame_tiles, x, vertical) for x in allowed[frame]}
        following, deep = {}, {}
        limits["advances"] += 4 * len(active)
        assert limits["advances"] <= steer.MAX_ADVANCES
        for (x, pose, camera), (force, prep, air) in active.items():
            relative = x // 16 - camera
            assert relative >= 80
            for direction, step, speed, clear, masked, moved in directional_steps(pose, pad):
                after = x + step
                if speed <= 0 or after not in hits:
                    continue
                whole = after // 16 - x // 16
                new_camera = camera + (whole if relative >= 112 else max(1, whole - 1)) if whole > 0 else camera
                if new_camera > steer.MAX_CAMERA:
                    continue
                hit = hits[after]
                if hit == "deep":
                    deep.setdefault((after, moved, new_camera), (force, prep, air + bytes((direction,))))
                elif hit in ("clear", "left"):
                    next_pose = clear if hit == "clear" else masked
                    following.setdefault((after, next_pose, new_camera), (force, prep, air + bytes((direction,))))
        layers.append(dict(frame=frame, live=len(following), deep_states=len(deep)))
        limits["peak_layer"] = max(limits["peak_layer"], len(following) + len(deep))
        assert limits["peak_layer"] <= jump.LAYER_LIMIT
        for (x, pose, camera), (force, prep, air) in deep.items():
            ties.append(dict(frame=frame, launch=steer.LAUNCH, held=steer.HOLD, x=x / 16,
                             camera=camera, speed=pose.speed, cache=pose.cache, force=pose.force,
                             starting_force=force, prep=list(prep), air=list(air), y=vertical[0],
                             facing=pose.facing, moving=pose.moving, collision=pose.collision,
                             running=pose.running, running_timer=pose.timer))
        active = following
    return layers, ties


def recover_contacts():
    archive, phase3, tiles, vertical, controls = phases.archived_controls()
    measured, receipt = phases.observed_roots(archive, phases.root_config(archive))
    assert not receipt["rejected"]
    roots, phase_steps = steer.floor_roots(archive, measured)
    terrain = jump.checked_terrain(archive, tiles)
    arc = {f: pose for f, pose in jump.vertical_path(steer.LAUNCH, steer.HOLD).items() if f <= steer.CONTACT}
    assert all((v[0], v[1] % 256) == vertical[f] for f, v in arc.items())
    jump.MIN_CONTACT = steer.KNOWN_CONTACT
    jump.ADVANCE_LIMIT = steer.MAX_ADVANCES
    corner.MAX_CAMERA = steer.MAX_CAMERA
    start_x = corner.state(archive[steer.START])[0].x16
    latest = start_x + 40 * (steer.PREPARED - steer.START)
    relaxed, allowed = jump.relaxed(set(range(start_x, latest + 1)), arc, terrain, tiles)
    launch_positions = {after - speed for after in allowed[steer.LAUNCH] for speed in range(41)}
    launches, ground, ground_stop = steer.prepare(roots, archive, launch_positions)
    limits = dict(advances=sum(layer["updates"] for layer in ground), peak_layer=0)
    layers, ties = tied_paths(launches, arc, terrain, tiles, allowed, limits)
    write(OUT / "contact-reconstruction.json", dict(**limits, layers=layers, ties=ties))
    prior = load(E359 / "evidence.json")
    assert ground_stop is None
    assert prior["controls"] == controls and prior["force_trace"] == receipt["trace_sha256"]
    assert prior["ground_control"] == phases.check_ground_recurrence(phase3, tiles)
    assert prior["verified_floor_phases"] == len(roots) and prior["verified_phase_steps"] == phase_steps
    assert prior["ground_layers"] == ground and prior["air_layers"] == layers
    assert prior["prepared_states"] == len(launches) and prior["relaxed_contact_x"] == relaxed[steer.CONTACT] / 16
    assert prior["advances"] == limits["advances"] and prior["peak_layer"] == limits["peak_layer"]
    best = max(ties, key=lambda row: (row["x"], -row["camera"], row["speed"], row["cache"], row["force"]))
    assert all(best[field] == value for field, value in prior["best"][str(steer.CONTACT)].items())
    assert len(ties) == prior["contacts_at_least_known"] == 22
    paths = sorted(ties, key=lambda row: (row["force"], row["speed"], row["cache"], row["running_timer"]))
    assert all((p["x"], p["camera"], p["frame"]) == (473.6875, 361, 6789) for p in paths)
    return dict(**limits, verified_ties=len(paths), paths=paths)


def contact_inputs(paths):
    _, lines, indices, _ = phases.H.h.read_movie(phases.PARENT)
    edits = {}
    expected = {}
    for index, path in enumerate(paths, 1):
        phase = next(n for n in range(64) if (220 + 28 * n) % 256 == path["starting_force"])
        prefix = {frame: "." + phases.buttons(lines, indices, frame)[1:]
                  for frame, _, _ in phases.preparation(phase)}
        prefix.update((frame, phases.pad(mask)) for frame, mask in enumerate(path["prep"], steer.START + 1))
        prefix.update((frame, phases.pad(64 | (128 if frame < steer.LAUNCH + steer.HOLD else 0) | direction))
                      for frame, direction in enumerate(path["air"], steer.LAUNCH))
        assert len(path["prep"]) == 6 and len(path["air"]) == 17 and max(prefix) == steer.CONTACT
        for variant in ("inherited", "right"):
            label = f"tie-{index:02d}-{variant}"
            edits[label] = prefix if variant == "inherited" else {**prefix, FLOOR: phases.pad(1)}
            expected[label] = path
    return edits, expected


def floor_signature(ram):
    pose, camera = corner.state(ram)
    vertical = tuple(ram[address] for address in (0xCE, 0x9F, 0x433, 0x416, 0x709, 0x70A))
    tiles = tuple(ram[(0x500 if x // 16 % 32 < 16 else 0x5D0) + x // 16 % 16 + y - 32]
                  for x, y in product(range(448, 577, 16), range(64, 209, 16)))
    return (replace(pose, collision=pose.collision & 3, running=bool(pose.running)), camera,
            vertical, bool(ram[0x0D] & 128), ram[0x785], tiles)


def archived_floors(saved):
    stock = LOCAL / "E316/floors"
    run = load(stock / "run.json")
    trace = stock / "trace.csv"
    toolchain = load(ROOT / "toolchain.json")
    assert run["status"] == "complete" and run["counters"]["control_replays"] == 1
    assert run["hashes_sha256"]["movie"] == phases.PARENT_SHA
    assert run["hashes_sha256"]["rom"] == toolchain["baseline"]["rom_file_sha256"]
    assert run["hashes_sha256"]["runner"] == phases.H.digest(ROOT / toolchain["nesl"]["executable_path"])
    trace_digest = phases.H.digest(trace)
    assert run["outputs_sha256"][trace.name] == trace_digest
    rows = {row["episode_id"]: bytes.fromhex(row["ram_hex"])
            for row in phases.H.rows(trace) if int(row["frame"]) == FLOOR}
    assert rows.pop("baseline") == saved[FLOOR] and len(rows) == 11
    for name in rows:
        movie = stock / "candidates" / f"{name}.fm2"
        assert run["candidate_sha256"][movie.name] == phases.H.digest(movie)
    rows["remake"] = saved[FLOOR]
    rows["early"] = corner.pinned(LOCAL / "E318/pinned-early-wall-jump", EARLY, FLOOR, FLOOR)[FLOOR]
    rows["speed"] = corner.pinned(LOCAL / "E294/direct-recovery", SPEED, FLOOR, FLOOR)[FLOOR]
    return rows, trace_digest


def floor_comparison(paths, saved):
    edits, expected = contact_inputs(paths)
    windows = ((phases.BRANCH, phases.BRANCH), (steer.CONTACT, FLOOR))
    native, receipt, _ = recover.batch("floors", edits, FLOOR, windows, saved, True)
    old_ram, archived_trace = archived_floors(saved)
    old_roots = {name: floor_signature(ram) for name, ram in old_ram.items()}
    observations, new_roots = {}, {}
    for label, frames in native.items():
        contact, second, floor = (recover.point(f, frames[f]) for f in (steer.CONTACT, 6790, FLOOR))
        target = expected[label]
        assert (contact["x"], contact["y"], contact["camera"], contact["speed"], contact["cache"],
                contact["force"], contact["facing"], contact["moving"], contact["running_flag"],
                contact["running_timer"], contact["side_timer"], contact["mask"]) == (
                    target["x"] - 1, target["y"], target["camera"], 0, target["cache"], target["force"],
                    target["facing"], target["moving"], target["running"], target["running_timer"], 16, 254,
                ), (label, contact, target)
        ram = frames[FLOOR]
        state = floor_signature(ram)
        same_movement = [name for name, old in old_roots.items() if old == state]
        same_ram = [name for name, old in old_ram.items() if old == ram]
        live = (floor["y"], floor["state"], floor["engine"]) == (128, 0, 8)
        assert all(name in same_movement for name in same_ram)
        if live and not same_movement and state not in new_roots.values():
            new_roots[label] = state
        observations[label] = dict(contact=contact, second=second, floor=floor,
                                   archived_movement_roots=same_movement, archived_full_ram_roots=same_ram,
                                   live_floor=live)
    return edits, native, dict(
        native=receipt, archived_floor_trace=archived_trace,
        distinct_live_new_roots=list(new_roots), observations=observations,
    )


def continuations(prefixes, native, floor_report, saved):
    _, lines, indices, _ = phases.H.h.read_movie(EARLY)
    early = {f: phases.buttons(lines, indices, f) for f in range(FLOOR + 1, 6818)}
    early_coast = {**early, 6813: phases.pad(64)}
    late_prep = {6797: phases.pad(66), 6798: phases.pad(193), 6799: phases.pad(64)}
    jobs, roots, seen = {}, {}, set()
    new = set(floor_report["distinct_live_new_roots"])
    for label, prefix in prefixes.items():
        if not floor_report["observations"][label]["live_floor"]:
            continue
        ram = native[label][FLOOR]
        key = floor_signature(ram)
        if key in seen:
            continue
        seen.add(key)
        alternatives = {"inherited": {}}
        if label in new:
            alternatives |= {"earlier": early, "earlier-coast": early_coast, "left-prep": late_prep}
        for name, release in alternatives.items():
            trial = f"{label}-{name}"
            jobs[trial] = {**prefix, **release}
            roots[trial] = label
    assert len(jobs) <= 178
    windows = ((phases.BRANCH, phases.BRANCH), (FLOOR, 6800), (6810, END))
    observed, receipt, movie_hashes = recover.batch("carries", jobs, END, windows, saved, True)
    stock_shelf = recover.point(6814, saved[6814])
    stock_end = recover.point(END, saved[END])
    rows = {}
    for trial, frames in observed.items():
        assert frames[FLOOR] == native[roots[trial]][FLOOR]
        first = next((f for f in range(6810, 6819) if open_support(frames[f])), None)
        support = recover.point(first, frames[first]) if first is not None else None
        sample = recover.point(6814, frames[6814])
        endpoint = recover.point(END, frames[END])
        shelf_gain = int(16 * (sample["x"] - stock_shelf["x"])) if open_support(frames[6814]) else None
        comparable = endpoint["engine"] == 8 and endpoint["speed"] == 40 and endpoint["separation"] >= 132
        end_gain = int(16 * (endpoint["x"] - stock_end["x"])) if comparable else None
        last_different = max((frame for frame in frames if frame >= FLOOR and frames[frame] != saved[frame]),
                             default=FLOOR - 1)
        rejoin = next((frame for frame in frames if frame >= FLOOR and frame > last_different), None)
        rows[trial] = dict(root=roots[trial], first_shelf=support, sample_6814=sample, end=endpoint,
                           shelf_gain_sixteenths=shelf_gain, end_gain_sixteenths=end_gain,
                           full_ram_rejoin=rejoin)

    useful = [trial for trial, row in rows.items() if (row["end_gain_sixteenths"] or 0) > 0]
    useful.sort(key=lambda trial: -rows[trial]["end_gain_sixteenths"])
    if not useful:
        useful = [trial for trial, row in rows.items() if (row["shelf_gain_sixteenths"] or 0) > 0
                  and row["sample_6814"]["separation"] >= 132]
        useful.sort(key=lambda trial: -rows[trial]["shelf_gain_sixteenths"])
    pins = {}
    recover.HERE = HERE
    for trial in useful[:2]:
        movie = OUT / "carries" / "candidates" / f"{trial}.fm2"
        assert movie_hashes[movie.name] == phases.H.digest(movie)
        pins[trial] = recover.pin(trial, movie, observed[trial], True)
    return dict(native=receipt, distinct_floor_roots=len(seen), observations=rows, pins=pins)


def open_support(ram):
    return (ram[0xCE], ram[0x1D], ram[0x490] & 3, ram[0x0E]) == (112, 0, 3, 8)


def compact():
    paths = load(OUT / "contacts.json")
    floors = load(OUT / "floors.json")
    carries = load(OUT / "carries.json")
    results = carries["observations"]
    floor_rows = floors["observations"]
    shelf = {name: row for name, row in results.items() if row["shelf_gain_sixteenths"] is not None}
    endpoints = {name: row for name, row in results.items() if row["end_gain_sixteenths"] is not None}
    early = {name: row for name, row in results.items() if row["first_shelf"] is not None}
    return dict(
        model=paths,
        first_foot_readouts=len({tuple(row["contact"].values()) for row in floor_rows.values()}),
        floors=floors["native"],
        archived_floor_trace=floors["archived_floor_trace"],
        floor_overlap={name: row["archived_movement_roots"] for name, row in floor_rows.items()
                       if row["archived_movement_roots"]},
        floor_full_ram_overlap={name: row["archived_full_ram_roots"] for name, row in floor_rows.items()
                                if row["archived_full_ram_roots"]},
        new_floor_witnesses={name: floor_rows[name]["floor"] for name in floors["distinct_live_new_roots"]},
        new_neutral_floor_rejoins={name: results[f"{name}-inherited"]["full_ram_rejoin"]
                                   for name in floors["distinct_live_new_roots"] if name.endswith("-inherited")},
        continuations=carries["native"], distinct_floor_roots=carries["distinct_floor_roots"],
        observed_shelves=len(early), comparable_6814=len(shelf), comparable_6843=len(endpoints),
        earliest_shelf=best_row(early, lambda r: (-r["first_shelf"]["frame"], r["first_shelf"]["x"])),
        best_6814=best_row(shelf, lambda r: (r["shelf_gain_sixteenths"], r["sample_6814"]["separation"])),
        best_6843=best_row(endpoints, lambda r: (r["end_gain_sixteenths"], r["end"]["separation"])),
        pins=carries["pins"],
    )


def best_row(rows, key):
    if not rows:
        return None
    name = max(rows, key=lambda name: key(rows[name]))
    return dict(trial=name, **rows[name])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("recover", "floors", "carries", "report"))
    args = parser.parse_args()
    if args.stage == "recover":
        result = recover_contacts()
        write(OUT / "contacts.json", result)
    elif args.stage == "report":
        result = compact()
    else:
        paths = load(OUT / "contacts.json")["paths"]
        saved = corner.pinned(LOCAL / "E311/fceux-transfer-001", phases.PARENT, phases.BRANCH, END)
        edits, native, floors = floor_comparison(paths, saved)
        write(OUT / "floors.json", floors)
        if args.stage == "carries":
            result = continuations(edits, native, floors, saved)
            write(OUT / "carries.json", result)
        else:
            result = floors
    print(json.dumps(result, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
