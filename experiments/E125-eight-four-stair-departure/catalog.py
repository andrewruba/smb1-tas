#!/usr/bin/env python3
"""Verify staircase observations and compute the ordinary recovery bound."""

from collections import Counter
import csv
import json

import scout
from scout import HERE, OUT, ROOT, file_digest


WITNESS = "j15239-coast-a1-steady"
DEADLINE = 15263


def digest(path):
    with path.open("rb") as stream:
        return file_digest(stream, "sha256").hexdigest()


def read(path):
    return json.loads(path.read_text())


def rows(path):
    with path.open(newline="") as stream:
        yield from csv.DictReader(stream)


def point(frame, ram):
    raw = ram[0x57]
    return dict(frame=frame, x=ram[0x86] + 256 * ram[0x6D] + ram[0x400] / 256, y=ram[0xCE],
                raw_speed=raw if raw < 128 else raw - 256, cached_speed=ram[0x700], force=ram[0x705],
                state=ram[0x1D], player_y_high=ram[0xB5], saved_input=ram[0x6FC], facing=ram[0x33])


def projected(position):
    updates = DEADLINE - position["frame"]
    return position["x"] + sum(min(40, position["raw_speed"] + 2 * i) for i in range(1, updates + 1)) / 16


def batch(family):
    folder = OUT / f"{family}-001"
    manifest = folder / "run.json"
    run = read(manifest)
    assert run["status"] == "complete" and run["config"] == scout.config(family)
    assert (run["distinct_movie_count"], run["counters"]["control_replays"]) == (421, 1)
    assert all(digest(folder / filename) == run["outputs_sha256"][filename]
               for filename in ("trace.csv", "milestones.csv"))
    observations, deadline = {}, []
    accepted = set()
    previous = {}
    for row in rows(folder / "trace.csv"):
        trial, frame = row["episode_id"], int(row["frame"])
        ram = bytes.fromhex(row["ram_hex"])
        if trial == "baseline" or ram[0xB5] != 1 or ram[0x0E] != 8:
            continue
        if previous.get(trial) == 0 and ram[0x1D] == 1 and ram[0x6FC] & 128:
            accepted.add(trial)
        previous[trial] = ram[0x1D]
        if frame == DEADLINE:
            deadline.append(dict(trial=trial, **point(frame, ram)))
        if trial == WITNESS:
            observations[frame] = ram

    floors = []
    milestones = Counter()
    for row in rows(folder / "milestones.csv"):
        if row["episode_id"] == "baseline":
            continue
        name, frame = row["milestone_id"], int(row["frame"])
        milestones[name] += 1
        if name.endswith("-floor") and frame <= DEADLINE:
            floors.append(dict(trial=row["episode_id"], floor=name, **point(frame, bytes.fromhex(row["ram_hex"]))))
    best_floor = max(floors, key=projected)
    best_deadline = max(deadline, key=lambda point: point["x"])
    return dict(manifest_sha256=digest(manifest), counters=run["counters"], milestones=dict(milestones),
                accepted_jump_count=len(accepted), best_deadline=best_deadline, best_floor=best_floor,
                best_optimistic_floor_x_15263=projected(best_floor), outputs=run["outputs_sha256"]), observations


def main():
    early, _ = batch("early")
    late, native = batch("late")
    assert (early["best_deadline"]["x"], late["best_deadline"]["x"]) == (86.625, 84.0)
    assert max(early["best_optimistic_floor_x_15263"], late["best_optimistic_floor_x_15263"]) < 92.5
    folder = OUT / "fceux-middle-step-coast-001"
    report = read(folder / "validation.json")
    toolchain = read(ROOT / "toolchain.json")
    movie = HERE / "candidates/middle-step-coast.fm2"
    assert report["status"] == "complete" and digest(movie) == report["hashes"]["movie"]
    assert report["hashes"]["emulator"] == toolchain["fceux"]["binary_sha256"]
    assert report["hashes"]["rom"] == toolchain["baseline"]["rom_file_sha256"]
    trace = folder / "trace.csv"
    assert digest(trace) == report["trace_sha256"]
    pinned = {int(row["frame"]): bytes.fromhex(row["ram_hex"]) for row in rows(trace)}
    assert len(native) == 53 and all(pinned[frame] == ram and len(ram) == 2048 for frame, ram in native.items())
    floor = point(15251, pinned[15251])
    assert (floor["x"], floor["y"], floor["state"], floor["raw_speed"]) == (60.9375, 96, 0, 21)
    assert pinned[15238][0x1D] == 2 and pinned[15239][0x1D] == 2 and pinned[15239][0x6FC] & 128
    models = [read(OUT / name) for name in ("model-evidence.json", "model-all-evidence.json")]
    assert all(model["model_sha256"] == digest(HERE / "model.cpp") and model["checked_updates"] == 198
               for model in models)
    assert [(model["includes_first_two_launches"], model["remaining_states"], model["final_frame"],
             model["transitions"]) for model in models] == [(False, 0, 15251, 21073820), (True, 0, 15253, 23470516)]
    return dict(native=dict(early=early, late=late), replay=dict(hashes=report["hashes"],
                trace_sha256=report["trace_sha256"], overlap=len(native),
                checkpoints=[point(f, pinned[f]) for f in (15223, 15235, 15238, 15239, 15251, 15263)]),
                selected_optimistic_x_15263=projected(floor), required_x_15263=92.5, models=models)


if __name__ == "__main__":
    print(json.dumps(main(), indent=2))
