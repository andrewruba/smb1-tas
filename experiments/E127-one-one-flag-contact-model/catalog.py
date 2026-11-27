#!/usr/bin/env python3
"""Verify the flag-base movement calculation and the original-start floor witness."""

from collections import Counter
import json

import prepare
from screen import DATA, HERE, OUT, ROOT, digest, pose, rows


WITNESS = "f22-floorTrue-jumpTrue"
FLOOR_MOVIE = HERE / "candidates/advanced-flag-floor.fm2"


def read(path):
    return json.loads(path.read_text())


def point(frame, ram):
    p = pose(ram)
    h = p.movement
    return dict(frame=frame, x=h.x16 / 16, y=p.y, state=h.state, engine=ram[0x0E], raw_speed=h.speed,
                force=h.force, cached_speed=h.cache, moving=h.moving, facing=h.facing, collision=h.collision)


def batch(label):
    folder = OUT / f"agent-flag/native-{label}-001"
    manifest = folder / "run.json"
    run = read(manifest)
    conf = prepare.config(label)
    assert run["status"] == "complete" and run["config"] == conf
    assert run["counters"]["control_replays"] == 1 and run["distinct_movie_count"] == len(conf["trials"]) + 1
    assert run["hashes_sha256"]["movie"] == prepare.PARENTS[label][1]
    assert all(digest(folder / filename) == run["outputs_sha256"][filename]
               for filename in ("trace.csv", "milestones.csv"))
    counts = Counter(row["milestone_id"] for row in rows(folder / "milestones.csv") if row["episode_id"] != "baseline")
    assert counts["low-direct"] == 0
    return dict(manifest_sha256=digest(manifest), counters=run["counters"], milestones=dict(counts),
                outputs=run["outputs_sha256"]), run


def trace(path, trial=None):
    return {int(r["frame"]): bytes.fromhex(r["ram_hex"]) for r in rows(path)
            if trial is None or r["episode_id"] == trial}


def main():
    phase, manifest = batch("phase")
    faster, _ = batch("faster")
    folder = OUT / "fceux-advanced-floor-001"
    validation = read(folder / "validation.json")
    runtime = read(ROOT / "toolchain.json")
    assert validation["status"] == "complete" and digest(folder / "trace.csv") == validation["trace_sha256"]
    assert digest(FLOOR_MOVIE) == validation["hashes"]["movie"] == manifest["candidate_sha256"][f"{WITNESS}.fm2"]
    assert validation["hashes"]["emulator"] == runtime["fceux"]["binary_sha256"]
    assert validation["hashes"]["rom"] == runtime["baseline"]["rom_file_sha256"]
    pinned = trace(folder / "trace.csv")
    native = trace(OUT / "agent-flag/native-phase-001/trace.csv", WITNESS)
    assert native and all(len(a) == 2048 and pinned[frame] == a for frame, a in native.items())
    recovered = trace(OUT / "agent-flag/native-faster-001/trace.csv", "phase10-pairs5-rightFalse")
    avoided = trace(OUT / "agent-flag/native-faster-001/trace.csv", "avoid-second-00")
    assert [point(f, pinned[f])["x"] for f in (1284, 1287)] == [3157.4375, 3157.125]
    assert [point(f, recovered[f])["x"] for f in (1281, 1284, 1287)] == [3155.9375, 3157.375, 3157.25]
    assert point(1282, avoided[1282])["x"] == 3155.4375

    model, advanced = (read(OUT / name) for name in ("screen-finite.json", "screen-advanced-floor.json"))
    assert (model["initial_states"], model["transitions"], sum(model["validated_updates"].values())) == (
        81, 7_997_542, 9_458)
    assert not model["witnesses"] and not advanced["direct_contact_leaders"]
    assert {row["frame"] for row in model["direct_contact_leaders"]} == {1288, 1289}
    assert {row["y"] for row in model["direct_contact_leaders"]} == {164}
    best = max(model["direct_contact_leaders"], key=lambda row: row["projected_castle_x"])
    assert (best["frame"], best["moving"], best["projected_castle_x"]) == (1288, 1, 3266.75)
    return dict(native=dict(phase=phase, faster=faster), independent_replay=dict(hashes=validation["hashes"],
                trace_sha256=validation["trace_sha256"], matching_ram_samples=len(native),
                checkpoints=[point(f, pinned[f]) for f in range(1281, 1288)]),
                restored_faster_prefix=[point(f, recovered[f]) for f in (1281, 1282, 1284, 1287)],
                avoided_second_stop=point(1282, avoided[1282]), best_castle_projection=best,
                model_sources={label: digest(DATA / f"{label}-001/trace.csv") for label in model["validated_updates"]},
                contact_model=model, advanced_floor_model=advanced)


if __name__ == "__main__":
    print(json.dumps(main(), indent=2))
