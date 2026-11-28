#!/usr/bin/env python3
"""Check the completed 4-1 flag observations and two original-start replays."""

from collections import Counter
import csv
import json
from pathlib import Path

from follow import OUT, digest


HERE = Path(__file__).resolve().parent
RUNS = ("scout", *(f"brick-{i:02d}" for i in range(1, 9)), "cache-replay")
PINS = {"early-brick": ("jump5351-hold3-right", 5386), "cached-floor": ("jump5352-hold8-left", 5417)}


def rows(path):
    with path.open(newline="") as stream:
        yield from csv.DictReader(stream)


def fields(ram):
    return dict(x=256 * ram[0x6D] + ram[0x86] + ram[0x400] / 256, y=ram[0xCE],
                speed=ram[0x57], cache=ram[0x700], engine=ram[0x0E])


def batch(name):
    directory = OUT / f"{name}-001"
    path = directory / "run.json"
    report = json.loads(path.read_text())
    assert report["status"] == "complete" and report["counters"]["control_replays"] == 1
    for output in ("milestones.csv", "trace.csv"):
        assert report["outputs_sha256"][output] == digest(directory / output)
    events = [row for row in rows(directory / "milestones.csv") if row["episode_id"] != "baseline"]
    flags = [(int(row["frame"]), bytes.fromhex(row["ram_hex"])[0xCE])
             for row in events if row["milestone_id"] == "flag"]
    data = dict(changed=report["distinct_movie_count"] - 1, advances=report["counters"]["emulated_frames"],
                events=dict(Counter(row["milestone_id"] for row in events)), earliest_flag=min(flags, default=None),
                manifest_sha256=digest(path), trace_sha256=report["outputs_sha256"]["trace.csv"])
    if name == "cache-replay":
        launch = [(int(row["frame"]), fields(ram), row["episode_id"])
                  for row in rows(directory / "trace.csv")
                  if row["episode_id"] != "baseline" and (ram := bytes.fromhex(row["ram_hex"]))[0xCE] == 166]
        frame, state, episode = max(launch, key=lambda item: item[1]["x"])
        data["farthest_running_height"] = dict(frame=frame, episode=episode, **state)
    return data


def replay(name, episode, checkpoint):
    native = OUT / "scout-001"
    folder = OUT / f"fceux-{name}-001"
    report_path = folder / "validation.json"
    report = json.loads(report_path.read_text())
    trace = folder / "trace.csv"
    assert report["status"] == "complete" and report["trace_sha256"] == digest(trace)
    movie = HERE / "candidates" / f"{name}.fm2"
    source_hash = json.loads((native / "run.json").read_text())["candidate_sha256"][f"{episode}.fm2"]
    assert digest(movie) == report["hashes"]["movie"] == source_hash
    fceux = {int(row["frame"]): bytes.fromhex(row["ram_hex"]) for row in rows(trace)}
    observed = {int(row["frame"]): bytes.fromhex(row["ram_hex"])
                for output in ("trace.csv", "milestones.csv")
                for row in rows(native / output) if row["episode_id"] == episode and int(row["frame"]) in fceux}
    assert observed and all(ram == fceux[frame] for frame, ram in observed.items())
    return dict(movie_sha256=source_hash, trace_sha256=digest(trace), validation_sha256=digest(report_path),
                matches=len(observed), checkpoint=dict(frame=checkpoint, **fields(fceux[checkpoint])))


if __name__ == "__main__":
    error = OUT / "cache-001/run.json"
    assert json.loads(error.read_text())["status"] == "failed"
    result = dict(native={name: batch(name) for name in RUNS},
                  replays={name: replay(name, *params) for name, params in PINS.items()},
                  failed_cache_manifest_sha256=digest(error))
    print(json.dumps(result, indent=2))
