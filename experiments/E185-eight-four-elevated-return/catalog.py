#!/usr/bin/env python3
"""Reproduce compact evidence for the elevated water-pipe return."""

import csv
import json
from pathlib import Path

from route import (END, MOUTH, OUT, PINS, ROOT, check_archived_motion, check_pins, digest,
                   floor_position, make_schedules, observed_roots, ram_state, read_trace, x_ticks)


HERE = Path(__file__).resolve().parent
MOVIE = HERE / "candidates/elevated-recovery.fm2"


def load_run(name):
    folder = OUT / f"{name}-001"
    manifest = folder / "run.json"
    run = json.loads(manifest.read_text())
    assert run["status"] == "complete"
    for name, expected in run["outputs_sha256"].items():
        assert digest(folder / name) == expected
    return folder, run


def evidence():
    check_pins()
    scout_folder, scout = load_run("scout")
    replay_folder, replay = load_run("replay")
    plan = make_schedules()
    roots = observed_roots(plan)
    modeled = json.loads((OUT / "steering.json").read_text())
    assert modeled["pinned_archived_updates"] == check_archived_motion()
    assert (modeled["loaded_floor_roots"], modeled["earliest_loaded_floor"]) == (
        len(roots), min(frame for frame, _, _ in roots.values()))
    assert modeled["qualifying"] == 0 and modeled["first_west_contact"] is None

    replay_rows = {}
    for episode, frame, ram in read_trace(replay_folder / "trace.csv"):
        if episode.startswith("leader-"):
            replay_rows.setdefault(episode, {})[frame] = ram
    for index, predicted in enumerate(modeled["leaders"], 1):
        ram = replay_rows[f"leader-{index:02d}"][END]
        assert floor_position(ram) and x_ticks(ram) == predicted["x_ticks"]
        assert list(ram_state(ram)) == predicted["motion"]
    assert len(replay_rows) == len(modeled["leaders"]) == 12
    assert digest(MOVIE) == replay["candidate_sha256"]["leader-01.fm2"]

    fceux = OUT / "fceux-elevated-001"
    fceux_report = json.loads((fceux / "validation.json").read_text())
    trace = fceux / "trace.csv"
    toolchain = json.loads((ROOT / "toolchain.json").read_text())
    assert fceux_report["status"] == "complete" and fceux_report["trace_sha256"] == digest(trace)
    assert fceux_report["hashes"]["movie"] == digest(MOVIE)
    assert fceux_report["hashes"]["rom"] == toolchain["baseline"]["rom_file_sha256"]
    assert fceux_report["hashes"]["emulator"] == toolchain["fceux"]["binary_sha256"]
    with trace.open(newline="") as stream:
        rows = {int(row["frame"]): bytes.fromhex(row["ram_hex"]) for row in csv.DictReader(stream)}
    assert list(rows) == list(range(16500, END + 1))
    assert rows == replay_rows["leader-01"]

    best = modeled["leaders"][0]
    root_frame, root_x, root_motion = roots[best["root"]]
    assert (best["x_ticks"], best["motion"][0], best["projected_ticks"] - MOUTH) == (55060, -21, 22)
    return dict(input_sha256={str(path.relative_to(ROOT)): sha for path, sha in PINS.items()},
                native=dict(scout=scout["counters"], replay=replay["counters"],
                            scout_manifest=digest(scout_folder / "run.json"),
                            replay_manifest=digest(replay_folder / "run.json"),
                            schedules=modeled["configured_input_schedules"],
                            changed_schedules=len(plan) - 1),
                modeled={key: value for key, value in modeled.items() if key != "leaders"},
                best=dict(origin=best["root"], origin_frame=root_frame, origin_x=root_x / 16,
                          origin_motion=list(root_motion), x_at_16532=best["x_ticks"] / 16,
                          motion_at_16532=best["motion"], projected_x_at_16548=best["projected_ticks"] / 16,
                          east_of_mouth=(best["projected_ticks"] - MOUTH) / 16,
                          movie_sha256=digest(MOVIE), fceux_trace_sha256=digest(trace),
                          matching_full_ram_samples=len(rows)))


if __name__ == "__main__":
    print(json.dumps(evidence(), indent=2))
