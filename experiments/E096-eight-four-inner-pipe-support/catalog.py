#!/usr/bin/env python3
"""Check the archived contacts and the selected original-start observations."""

from collections import Counter
import csv
from hashlib import sha256
import json
from pathlib import Path


HERE = Path(__file__).resolve().parent
OUT = HERE.parents[1] / "local/experiments/E096"
SEEDS = json.loads((HERE / "seeds.json").read_text())["seeds"]
SELECTED = {"inner": ("long-air", "no-jump-neutral", "inner-wall.fm2"),
            "jump": ("early-ground", "j16165-both-right-h6-r1-d", "late-jump.fm2")}
FIELDS = {"x_page": 0x6d, "x": 0x86, "x_sub": 0x400, "x_speed": 0x57,
          "x_force": 0x705, "x_absolute": 0x700, "facing": 0x33, "moving": 0x45,
          "state": 0x1d, "y": 0xce, "collision": 0x490, "side_timer": 0x785,
          "area_pointer": 0x750, "engine": 0x0e}


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def rows(path):
    with path.open() as stream:
        yield from csv.DictReader(stream)


def read_trials(path, selected):
    report = json.loads((path / "run.json").read_text())
    assert report["status"] == "complete" and report["counters"]["control_replays"] == 1
    for name in ("milestones.csv", "trace.csv"):
        assert digest(path / name) == report["outputs_sha256"][name]
    counts = Counter(row["milestone_id"] for row in rows(path / "milestones.csv")
                     if row["episode_id"] != "baseline")
    assert counts["entry"] == 0 and counts["fish"] == 0
    best_x = None
    snapshots = {}
    for row in rows(path / "trace.csv"):
        frame, trial = int(row["frame"]), row["episode_id"]
        if frame != 16183 and trial != selected:
            continue
        ram = bytes.fromhex(row["ram_hex"])
        if trial == selected:
            snapshots[frame] = ram
        if (trial != "baseline" and frame == 16183 and ram[0x0e] == 8
                and ram[0xb5] == 1 and 64 <= ram[0xce] <= 68):
            x = ram[0x6d] * 256 + ram[0x86] + ram[0x400] / 256
            best_x = x if best_x is None else max(best_x, x)
    return dict(commit=report["source"]["commit"], counters=report["counters"],
                outputs_sha256=report["outputs_sha256"], milestones=dict(counts),
                best_landing_band_x_on_16183=best_x), snapshots


def compare(name, seed, trial, retained, snapshots):
    native = OUT / f"continue-{seed}-001"
    report = json.loads((native / "run.json").read_text())
    replay = OUT / f"fceux-{name}-001"
    info = json.loads((replay / "validation.json").read_text())
    assert info["status"] == "complete" and digest(replay / "trace.csv") == info["trace_sha256"]
    assert info["hashes"]["movie"] == digest(HERE / "candidates" / retained)
    assert info["hashes"]["movie"] == report["candidate_sha256"][f"{trial}.fm2"]
    branch = SEEDS[seed]["pose"]["frame"]
    assert set(snapshots) == {*range(branch + 1, 16178), *range(16181, 16186)}
    observed = {int(row["frame"]): row for row in rows(replay / "trace.csv")}
    for frame, ram in snapshots.items():
        assert all(int(observed[frame][field]) == ram[address]
                   for field, address in FIELDS.items()), frame
    frames = (16166, 16167, 16168, 16169) if name == "inner" else (16164, 16165, 16174, 16183)
    return dict(hashes=info["hashes"], trace_sha256=info["trace_sha256"],
                comparisons=len(snapshots) * len(FIELDS),
                samples={frame: {field: int(observed[frame][field]) for field in FIELDS}
                         for frame in frames})


def main():
    results = {}
    observations = {}
    for seed in SEEDS:
        choice = next(((name, trial, retained) for name, (source, trial, retained) in SELECTED.items()
                       if source == seed), None)
        results[seed], snapshots = read_trials(OUT / f"continue-{seed}-001", choice[1] if choice else None)
        if choice:
            name, trial, retained = choice
            observations[name] = compare(name, seed, trial, retained, snapshots)
    assert max(result["best_landing_band_x_on_16183"] for result in results.values()
               if result["best_landing_band_x_on_16183"] is not None) == 2431.6875
    return dict(native=results, fceux=observations)


if __name__ == "__main__":
    print(json.dumps(main(), indent=2))
