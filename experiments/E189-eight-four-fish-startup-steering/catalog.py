#!/usr/bin/env python3
"""Check the native routes and original-start FCEUX witness against the model."""

import csv
import json
from pathlib import Path

from start import CAP, END, OUT, PINS, ROOT, configuration, digest, pinned_rows, position


HERE = Path(__file__).resolve().parent
MOVIE = HERE / "candidates/earlier-coast.fm2"
SELECTED = "launch-02-hold-30"


def x_ticks(ram):
    assert ram[0x400] % 16 == 0
    return (ram[0x6D] * 256 + ram[0x86]) * 16 + ram[0x400] // 16


def motion(ram):
    raw = ram[0x57]
    return [raw if raw < 128 else raw - 256, ram[0x705], ram[0x700],
            ram[0x33], ram[0x45], bool(ram[0x703]), ram[0x783]]


def evidence():
    control = pinned_rows()
    model_path = OUT / "model.json"
    report = json.loads(model_path.read_text())
    folder = OUT / "start-001"
    manifest_path = folder / "run.json"
    run = json.loads(manifest_path.read_text())
    assert run["status"] == "complete"
    assert json.loads((OUT / "start.json").read_text()) == configuration(report)
    for name, expected in run["outputs_sha256"].items():
        assert digest(folder / name) == expected
    assert digest(MOVIE) == run["candidate_sha256"][f"{SELECTED}.fm2"]

    native = {}
    with (folder / "trace.csv").open(newline="") as stream:
        for row in csv.DictReader(stream):
            native.setdefault(row["episode_id"], {})[int(row["frame"])] = bytes.fromhex(row["ram_hex"])
    baseline = native.pop("baseline")
    assert len(native) == run["counters"]["episodes"] - 1 == 57
    assert all(x_ticks(ram) == position(control[frame]) for frame, ram in baseline.items())
    for label, frames in native.items():
        modeled = report["leaders"][int(label.split("-")[1]) - 1]
        assert x_ticks(frames[CAP]) / 16 == modeled["predicted_x"]
        assert motion(frames[CAP]) == modeled["predicted_motion"]
    peaks = [(x_ticks(ram) - x_ticks(baseline[frame]), frame, label)
             for label, frames in native.items() for frame, ram in frames.items()]
    lead, lead_frame, lead_seed = max(peaks)
    assert (lead, lead_frame) == (7, 16380)
    assert all(x_ticks(tape[frame]) <= x_ticks(baseline[frame])
               for tape in native.values() for frame in (CAP, END))

    with (folder / "milestones.csv").open(newline="") as stream:
        supports = {row["episode_id"]: int(row["frame"]) for row in csv.DictReader(stream)}
    assert min(supports.values()) == supports["baseline"] == 16422
    assert len(supports) == 36
    fceux = OUT / "fceux-earlier-coast-001"
    validation = json.loads((fceux / "validation.json").read_text())
    trace = fceux / "trace.csv"
    toolchain = json.loads((ROOT / "toolchain.json").read_text())
    assert validation["status"] == "complete" and validation["trace_sha256"] == digest(trace)
    assert validation["hashes"]["emulator"] == toolchain["fceux"]["binary_sha256"]
    assert validation["hashes"]["rom"] == toolchain["baseline"]["rom_file_sha256"]
    assert validation["hashes"]["movie"] == digest(MOVIE)
    with trace.open(newline="") as stream:
        fceux_rows = {int(row["frame"]): bytes.fromhex(row["ram_hex"]) for row in csv.DictReader(stream)}
    assert list(fceux_rows) == list(range(16375, END + 1)) and fceux_rows == native[SELECTED]

    selected = native[SELECTED]
    assert all(x_ticks(baseline[frame]) - x_ticks(selected[frame]) == 2 for frame in (CAP, END))
    return dict(input_sha256={str(path.relative_to(ROOT)): value for path, value in PINS.items()},
                model={key: value for key, value in report.items() if key != "leaders"},
                model_sha256=digest(model_path),
                native=dict(counters=run["counters"], manifest_sha256=digest(manifest_path),
                            matched_cap_profiles=len(native), changed_high_pipe_supports=len(supports) - 1,
                            earliest_high_pipe=min(supports.values()),
                            highest_transient_lead=lead / 16, lead_frame=lead_frame, lead_trial=lead_seed,
                            furthest_at_cap=max(x_ticks(tape[CAP]) for tape in native.values()) / 16,
                            furthest_at_handoff=max(x_ticks(tape[END]) for tape in native.values()) / 16),
                selected=dict(trial=SELECTED, movie_sha256=digest(MOVIE), fceux_trace_sha256=digest(trace),
                              matched_full_ram_samples=len(fceux_rows), high_pipe_frame=supports[SELECTED],
                              positions={frame: x_ticks(selected[frame]) / 16
                                         for frame in (16376, 16378, CAP, supports[SELECTED], END)}))


if __name__ == "__main__":
    print(json.dumps(evidence(), indent=2))
