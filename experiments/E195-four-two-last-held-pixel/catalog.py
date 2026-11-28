#!/usr/bin/env python3
"""Summarize the four bounded steering batches and verify selected traces."""

import csv
from hashlib import file_digest
import json
from pathlib import Path

from scout import OUT


HERE = Path(__file__).resolve().parent
RUNS = ("side-0", "side-1", "floor-0", "floor-1")
PINS = {
    "earlier-release": ("side-0", "directions-00222", (6958, 6963, 6982)),
    "longer-hold": ("floor-1", "directions-33323", (6959, 6963, 6982)),
}


def digest(path):
    with path.open("rb") as stream:
        return file_digest(stream, "sha256").hexdigest()


def rows(path):
    with path.open(newline="") as stream:
        for row in csv.DictReader(stream):
            yield row["episode_id"] if "episode_id" in row else None, int(row["frame"]), bytes.fromhex(row["ram_hex"])


def position(ram):
    return 16 * (256 * ram[0x6D] + ram[0x86]) + ram[0x400] // 16


def camera(ram):
    return 256 * ram[0x71A] + ram[0x71C]


def pose(ram):
    return dict(x=position(ram) / 16, y=ram[0xCE], camera=camera(ram),
                separation=position(ram) // 16 - camera(ram),
                speed=ram[0x57], timer=ram[0x785])


def screen(name):
    directory = OUT / f"{name}-001"
    report = directory / "run.json"
    trace = directory / "trace.csv"
    model = json.loads(report.read_text())
    assert model["status"] == "complete" and model["counters"]["control_replays"] == 1
    assert model["outputs_sha256"]["trace.csv"] == digest(trace)
    states = {t: {} for t in (6958, 6963, 6982)}
    for episode, frame, ram in rows(trace):
        if frame in states:
            states[frame][episode] = ram
    changes = model["distinct_movie_count"] - 1
    assert all(len(bucket) == changes + 1 for bucket in states.values())
    changed = set(states[6982]) - {"baseline"}
    held = [pose(states[6963][episode]) for episode in changed if states[6963][episode][0x785]]
    finish = [pose(states[6982][episode]) for episode in changed if states[6982][episode][0x0E] == 8]
    pace = [p for p in finish if p["x"] >= 911.625]
    evidence = dict(changed=changes, pace=len(pace), qualified=sum(p["separation"] >= 132 for p in pace),
                    held_x=max(p["x"] for p in held), pace_separation=max(p["separation"] for p in pace),
                    farthest_x=max(p["x"] for p in finish), report_sha256=digest(report), trace_sha256=digest(trace))
    if name.startswith("side"):
        can_reach = []
        for episode in changed:
            ram = states[6958][episode]
            # The timer expires before scrolling on the update at zero.
            held_updates = max(0, ram[0x785] - 1)
            relaxed_x = position(ram) + sum(min(ram[0x57] + 2 * update, 40)
                                            for update in range(1, held_updates + 1))
            if relaxed_x // 16 - camera(ram) >= 132:
                can_reach.append(ram)
        assert can_reach and all(ram == states[6958]["baseline"] for ram in can_reach)
        evidence["changed_side_inputs_passing_relaxed_cutoff"] = len(can_reach)
        evidence["distinct_passing_states"] = 1
    return evidence


def pin(name, native, episode, checkpoints):
    directory = OUT / f"fceux-{name}-002"
    report_path = directory / "validation.json"
    trace_path = directory / "trace.csv"
    report = json.loads(report_path.read_text())
    movie = HERE / "candidates" / f"{name}.fm2"
    native_dir = OUT / f"{native}-001"
    native_report = json.loads((native_dir / "run.json").read_text())
    assert report["status"] == "complete" and report["trace_sha256"] == digest(trace_path)
    assert digest(movie) == report["hashes"]["movie"] == native_report["candidate_sha256"][f"{episode}.fm2"]
    replay = {frame: ram for _, frame, ram in rows(trace_path)}
    shared = [(frame, ram) for key, frame, ram in rows(native_dir / "trace.csv")
              if key == episode and frame in replay]
    assert shared and all(ram == replay[frame] for frame, ram in shared)
    return dict(observations={frame: pose(replay[frame]) for frame in checkpoints},
                full_ram_matches=len(shared), movie_sha256=digest(movie), trace_sha256=digest(trace_path),
                validation_sha256=digest(report_path))


if __name__ == "__main__":
    result = dict(batches={name: screen(name) for name in RUNS},
                  replays={name: pin(name, *args) for name, args in PINS.items()})
    print(json.dumps(result, indent=2))
