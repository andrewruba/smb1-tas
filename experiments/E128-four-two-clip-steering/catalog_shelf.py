#!/usr/bin/env python3
"""Verify the World 4-2 shelf evidence and selected original-start replays."""

from collections import Counter
import json

import acceleration
from catalog_clip import point, rows
import early_edge
import second_edge
from steer import HERE, MOVIE_SHA, OUT, ROOT, digest


UPPER_SHA = "fa025e7518acd7217528d5b89d848c92e4a011c96124c54e623fd37b6cd3913d"
SOURCE_DEADLINE = 7152
REQUIRED_X = 1336.625
GAP_SHA = "29b68f7033e9293446e9de79e73552355685c787209524b9c0de377ae0d2f742"
PAIR_SHA = "eae7306e1ad11e54502f22c9e3776e23cc8318a628c09bc81d89cf75922a1ae8"
STRIP_SHA = "904b82d9c43031a6d7cb7b03d8ebd2c59b3c7bb5e933843b8760fa900c301536"


def read(path):
    return json.loads(path.read_text())


def batch(folder, config, movie_sha, rom_sha):
    manifest = folder / "run.json"
    run = read(manifest)
    assert run["status"] == "complete" and run["config"] == config
    assert run["hashes_sha256"]["movie"] == movie_sha and run["hashes_sha256"]["rom"] == rom_sha
    count = len(config["trials"]) + 1
    assert run["counters"]["episodes"] == run["distinct_movie_count"] == count
    assert run["counters"]["control_replays"] == 1
    outputs = {name: digest(folder / name) for name in ("complete.txt", "episodes.csv", "milestones.csv", "trace.csv")}
    assert all(run["outputs_sha256"][name] == sha for name, sha in outputs.items())
    changed = [dict(trial=row["episode_id"], milestone=row["milestone_id"],
                    **point(int(row["frame"]), bytes.fromhex(row["ram_hex"])))
               for row in rows(folder / "milestones.csv") if row["episode_id"] != "baseline"]
    counts = dict(sorted(Counter(row["milestone"] for row in changed).items()))
    record = dict(manifest_sha256=digest(manifest), config_sha256=run["hashes_sha256"]["config"],
                  outputs_sha256=outputs, counters=run["counters"], milestone_counts=counts)
    return record, run["candidate_sha256"], changed


def native_config(path):
    run = read(path / "run.json")
    config = path.parent / (path.name[: -len("-001")] + ".json")
    if path.name == "goombas-001":
        config = path.parent / "shelf-goombas.json"
    assert digest(config) == run["hashes_sha256"]["config"]
    return read(config)


def replay(label, folder, trial, checks, native_hashes, toolchain):
    replay_folder = OUT / f"fceux-{label}-001"
    report = read(replay_folder / "validation.json")
    movie, frames = checks
    sha = digest(HERE / f"candidates/{movie}.fm2")
    assert report["status"] == "complete"
    assert report["hashes"]["movie"] == sha == native_hashes[trial + ".fm2"]
    assert report["hashes"]["emulator"] == toolchain["fceux"]["binary_sha256"]
    assert report["hashes"]["rom"] == toolchain["baseline"]["rom_file_sha256"]
    trace = replay_folder / "trace.csv"
    assert digest(trace) == report["trace_sha256"]
    pin = {int(row["frame"]): bytes.fromhex(row["ram_hex"]) for row in rows(trace)}
    selected = {int(row["frame"]): bytes.fromhex(row["ram_hex"]) for row in rows(folder / "trace.csv")
                if row["episode_id"] == trial and int(row["frame"]) in pin}
    assert selected and all(pin[frame] == ram and len(ram) == 2048 for frame, ram in selected.items())
    return dict(movie=movie + ".fm2", hashes=report["hashes"], trace_sha256=report["trace_sha256"],
                native_ram_matches=len(selected), checkpoints=[point(frame, pin[frame]) for frame in frames])


def audit_early(runtime, rom, batches, replays):
    opening, facing, pair = (OUT / f"agent-{part}" for part in ("opening", "facing", "pair"))
    tests = ((opening / "earlier-thin-block-001", second_edge.MOVIE_SHA),
             (opening / "early-ground-pulse-001", second_edge.MOVIE_SHA),
             (opening / "gap-first-jump-001", GAP_SHA),
             (opening / "gap-cross-001", GAP_SHA),
             (opening / "early-west-lane-001", second_edge.MOVIE_SHA),
             (facing / "facing-001", second_edge.MOVIE_SHA),
             (facing / "jump-geometry-001", early_edge.MOVIE_SHA),
             (pair / "first-bricks-0-001", PAIR_SHA),
             (pair / "first-bricks-1-001", PAIR_SHA),
             (pair / "second-strip-0-001", STRIP_SHA),
             (pair / "second-strip-1-001", STRIP_SHA))
    selected = {
        "facing-001": ("earliest-lower-launch", "air-llbrrrrrr", (6903, 6906, 6912, 6913, 6923)),
        "gap-cross-001": ("early-lift-crossing", "j6978-h9-k7011-h7", (6978, 6984, 6995, 7011, 7045)),
    }
    for folder, parent in tests:
        record, hashes, _ = batch(folder, native_config(folder), parent, rom)
        if folder.name in selected:
            label, trial, frames = selected[folder.name]
            replays[label] = replay(label, folder, trial, (label, frames), hashes, runtime)
        if folder.name == "gap-cross-001":
            terminal = [point(7045, bytes.fromhex(row["terminal_ram_hex"]))
                        for row in rows(folder / "episodes.csv") if row["episode_id"] != "baseline" and row["engine"] == "8"]
            relevant = [row for row in terminal if row["x"] >= REQUIRED_X - (SOURCE_DEADLINE - 7045) * 2.5]
            grounded = [row for row in relevant if row["state"] == 0 and row["y"] == 176]
            assert (len(relevant), len(grounded)) == (531, 469)
            assert max(row["integer_separation"] for row in relevant) == 131
            record["position_qualifiers"] = len(relevant)
            record["grounded_position_qualifiers"] = len(grounded)
            record["greatest_separation_at_position"] = max(row["integer_separation"] for row in relevant)
        batches[folder.name.removesuffix("-001")] = record

    for launch in early_edge.LAUNCHES:
        name = f"early-edge-{launch}"
        record, _, events = batch(OUT / f"{name}-001", early_edge.config(launch), early_edge.MOVIE_SHA, rom)
        terminal = [row for row in events if row["milestone"] == "still-live"]
        record["best_separated"] = max(terminal, key=lambda row: (row["integer_separation"], row["x"]))
        record["furthest"] = max(terminal, key=lambda row: row["x"])
        assert record["best_separated"]["integer_separation"] == (126 if launch == 6924 else 122)
        batches[name] = record


def main():
    runtime = read(ROOT / "toolchain.json")
    rom = runtime["baseline"]["rom_file_sha256"]
    batches, replays = {}, {}
    agent = OUT / "agent-opening"
    acceleration_folder = OUT / "thin-strip-acceleration-001"
    selected = (("upper-shelf", agent / "shelf-001", "h19-shelf-run", MOVIE_SHA,
                 "upper-shelf-run", (6733, 6772, 6784, 6814, 6843)),
                ("lower-launch", agent / "goombas-001", "j6853-h1-brake1", UPPER_SHA,
                 "lower-launch", (6876, 6903, 6912, 6913, 6923, 6926)),
                ("thin-strip", agent / "thin-block-001", "p0-r6951", second_edge.MOVIE_SHA,
                 "thin-strip-contact", (6943, 6949, 6951, 6962, 6979)),
                ("thin-recovery", acceleration_folder, "accelerate-xxxxrrrr", acceleration.MOVIE_SHA,
                 "thin-strip-recovery", (6962, 6966, 6970, 6979)))
    for label, folder, trial, parent, movie, frames in selected:
        config = acceleration.config() if folder == acceleration_folder else native_config(folder)
        record, native_hashes, events = batch(folder, config, parent, rom)
        batches[label] = record
        replays[label] = replay(label, folder, trial, (movie, frames), native_hashes, runtime)
        if label == "thin-recovery":
            best = max(events, key=lambda row: (row["x"], row["integer_separation"]))
            assert (best["trial"], best["x"], best["raw_speed"], best["integer_separation"]) == (trial, 902.5625, 36, 131)
    for hold in second_edge.HOLDS:
        name = f"second-edge-{hold}"
        record, _, events = batch(OUT / f"{name}-001", second_edge.config(hold), second_edge.MOVIE_SHA, rom)
        terminal = [row for row in events if row["milestone"] == "end-live"]
        record["best_separated"] = max(terminal, key=lambda row: (row["integer_separation"], row["x"]))
        record["best_on_bricks"] = max((row for row in terminal if row["y"] <= 128),
                                       key=lambda row: row["x"], default=None)
        batches[name] = record
    audit_early(runtime, rom, batches, replays)
    assert replays["upper-shelf"]["checkpoints"][-1]["x"] == 615.5625
    bound = best["x"] + (SOURCE_DEADLINE - best["frame"]) * 2.5
    return dict(native_batches=batches, independent_replays=replays,
                recovery_at_6979=best, ordinary_cap_projection=dict(source_frame=SOURCE_DEADLINE,
                                                                  x=bound, required_x=REQUIRED_X))


if __name__ == "__main__":
    print(json.dumps(main(), indent=2))
