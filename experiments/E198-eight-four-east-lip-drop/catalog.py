#!/usr/bin/env python3
"""Check selected Super Mario Bros. pipe-drop witnesses against native observations."""

import csv
import json

from drop import HERE, OUT, ROOM, ROOT, WATER, digest, matches, observations, position, x_ticks


WITNESSES = {
    "earliest-floor": ("left-c16490x6-p16501", "fceux-earliest-001"),
    "projected-lead": ("left-c16491x4-p0", "fceux-best-002"),
}


def replayed(folder, movie):
    trace = folder / "trace.csv"
    validation = json.loads((folder / "validation.json").read_text())
    toolchain = json.loads((ROOT / "toolchain.json").read_text())
    assert validation["status"] == "complete"
    assert validation["hashes"]["movie"] == digest(movie)
    assert validation["hashes"]["rom"] == toolchain["baseline"]["rom_file_sha256"]
    assert validation["hashes"]["emulator"] == toolchain["fceux"]["binary_sha256"]
    assert validation["trace_sha256"] == digest(trace)
    with trace.open(newline="") as stream:
        rows = {int(row["frame"]): bytes.fromhex(row["ram_hex"]) for row in csv.DictReader(stream)}
    return validation, rows


def return_test():
    screen_path = OUT / "return-screen.json"
    screen = json.loads(screen_path.read_text())
    assert screen["status"] == "complete"
    folder = OUT / "return-001"
    manifest = folder / "run.json"
    trace = folder / "trace.csv"
    milestones = folder / "milestones.csv"
    report = json.loads(manifest.read_text())
    assert report["status"] == "complete"
    for path in (trace, milestones):
        assert report["outputs_sha256"][path.name] == digest(path)

    lead = None
    supported = 0
    for label, frame, ram in observations(trace):
        if frame != 16548 or label == "baseline" or not matches(ram, {**ROOM, **WATER}):
            continue
        supported += ram[0x1D] == 0 and ram[0xCE] == 80
        candidate = x_ticks(ram), label, position(ram, frame)
        if lead is None or candidate < lead:
            lead = candidate

    with milestones.open(newline="") as stream:
        marks = [row for row in csv.DictReader(stream) if row["episode_id"] != "baseline"]
    assert lead is not None
    return dict(
        model_updates=screen["model_updates"], peak_states=screen["peak"],
        checked_ground_updates=screen["checked_movements"],
        launch_profiles={frame: len(rows) for frame, rows in screen["leaders"].items()},
        native_counters=report["counters"], screen_sha256=digest(screen_path),
        manifest_sha256=digest(manifest), trace_sha256=digest(trace),
        actual_pipe_entries=sum(row["milestone_id"] == "water-pipe" for row in marks),
        playable_water_arrivals=sum(row["milestone_id"] == "playable-water" for row in marks),
        deadline_ground_supports=supported, closest_deadline_pose=dict(episode=lead[1], **lead[2]),
    )


def main():
    scout = OUT / "drop-001"
    evidence = json.loads((OUT / "findings.json").read_text())
    assert evidence["native_trace_sha256"] == digest(scout / "trace.csv")
    assert evidence["native_run_manifest_sha256"] == digest(scout / "run.json")
    native = {label: {} for label, _ in WITNESSES.values()}
    for label, frame, ram in observations(scout / "trace.csv"):
        if label in native:
            native[label][frame] = ram
    replays = {}
    for name, (label, folder) in WITNESSES.items():
        movie = HERE / "candidates" / f"{name}.fm2"
        assert digest(movie) == digest(scout / "candidates" / f"{label}.fm2")
        validation, replay = replayed(OUT / folder, movie)
        assert list(replay) == list(range(16488, 16533))
        shared = native[label].keys() & replay.keys()
        assert len(shared) == 44 and all(native[label][frame] == replay[frame] for frame in shared)
        replays[name] = dict(episode=label, movie_sha256=digest(movie),
                             rom_sha256=validation["hashes"]["rom"],
                             fceux_sha256=validation["hashes"]["emulator"],
                             trace_sha256=validation["trace_sha256"], matching_full_ram_samples=len(shared))
    evidence["fceux_replays"] = replays
    evidence["return_test"] = return_test()
    print(json.dumps(evidence, indent=2))


if __name__ == "__main__":
    main()
