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
LIFT_SHA = "5efac827637090e883ade4ed1fce7bd53628594160eb42ad5d0ba632108256e8"
VINE_LIFT_SHA = "9aaa96216813d4f10484ac463785eafb03a7a839330fdef5b2c07f72396e1780"
APPROACH_SHA = "f80bee18caf39e434334713b8d117baa9ebc184c913bf4809daa8c1428b515ae"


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
    name = path.name.removesuffix("-001")
    config_name = {"goombas": "shelf-goombas", "late-vine-transfer": "late-transfer",
                   "cam1217-vine": "cam1217"}.get(name, name)
    config = path.parent / (config_name + ".json")
    assert digest(config) == run["hashes_sha256"]["config"]
    return read(config)


def replay(label, folder, trial, checks, native_hashes, toolchain):
    replay_folder = OUT / f"fceux-{label}-001"
    report = read(replay_folder / "validation.json")
    movie, frames = checks
    path = HERE / f"candidates/{movie}.fm2" if movie else folder / "candidates" / f"{trial}.fm2"
    sha = digest(path)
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
    return dict(movie=str(path.relative_to(ROOT)), hashes=report["hashes"], trace_sha256=report["trace_sha256"],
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


def audit_pipe(runtime, rom, batches, replays):
    opening = OUT / "agent-opening"
    for label, parent in (("late-transfer", LIFT_SHA), ("late-vine-transfer", VINE_LIFT_SHA),
                          ("cam1217", APPROACH_SHA), ("cam1217-vine", APPROACH_SHA)):
        folder = opening / f"{label}-001"
        if label == "cam1217":
            parent = read(opening / "late-transfer-001/run.json")["candidate_sha256"]["p7063-h27-q7101-h20.fm2"]
        record, hashes, events = batch(folder, native_config(folder), parent, rom)
        batches[label] = record
        if label == "late-vine-transfer":
            selection = ("plant-free-approach", (7025, 7045, 7147, 7152))
            replays["plant-free-approach"] = replay("plant-free-approach", folder, "p7063-h27-q7101-h20",
                                                    selection, hashes, runtime)
        if label == "cam1217-vine":
            latches = {row["trial"]: row for row in events if row["milestone"] == "any-latch"}
            bad_pointer = {row["trial"]: row for row in events if row["milestone"] == "bad-pointer"}
            delays = Counter(bad_pointer[trial]["frame"] - row["frame"] for trial, row in latches.items())
            assert len(latches) == 16 and all(row["camera"] == 1217 for row in latches.values())
            assert delays == {0: 7, 1: 9}
            record["wrong_destination_delay_from_latch"] = dict(delays)
            selections = (("early-latch-wrong-destination", "d7159-from1347-x21568-n11", (7158, 7159, 7160, 7207, 7239)),
                          ("zero-scroll-wrong-destination", "d7160-from1348-x21581-n15", (7159, 7160, 7161, 7207, 7239)))
            for name, trial, frames in selections:
                movie = name if name == "early-latch-wrong-destination" else None
                evidence = replay(name, folder, trial, (movie, frames), hashes, runtime)
                trace = OUT / f"fceux-{name}-001/trace.csv"
                states = {int(row["frame"]): bytes.fromhex(row["ram_hex"]) for row in rows(trace)}
                for check in evidence["checkpoints"]:
                    ram = states[check["frame"]]
                    check.update(engine=ram[0x0E], saved_scroll=ram[0x6FF], change_timer=ram[0x6DE])
                replays[name] = evidence
            earliest = replays["early-latch-wrong-destination"]["checkpoints"]
            zero = replays["zero-scroll-wrong-destination"]["checkpoints"]
            assert (earliest[1]["engine"], earliest[1]["pointer"], earliest[2]["pointer"]) == (3, 47, 66)
            assert (zero[1]["engine"], zero[1]["saved_scroll"], zero[1]["pointer"]) == (3, 0, 66)
            assert all(check["camera"] == 1217 for check in zero[1:4])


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
    audit_pipe(runtime, rom, batches, replays)
    assert replays["upper-shelf"]["checkpoints"][-1]["x"] == 615.5625
    bound = best["x"] + (SOURCE_DEADLINE - best["frame"]) * 2.5
    return dict(native_batches=batches, independent_replays=replays,
                recovery_at_6979=best, ordinary_cap_projection=dict(source_frame=SOURCE_DEADLINE,
                                                                  x=bound, required_x=REQUIRED_X))


if __name__ == "__main__":
    print(json.dumps(main(), indent=2))
