#!/usr/bin/env python3
"""Verify the phase batches and selected original-start observations."""

from collections import Counter
import csv
from hashlib import sha256
import json
from pathlib import Path

from phase import OUT, PARENTS


FIELDS = {"x_page": 0x6d, "x": 0x86, "x_sub": 0x400, "x_speed": 0x57,
          "x_force": 0x705, "x_absolute": 0x700, "facing": 0x33, "moving": 0x45,
          "state": 0x1d, "y": 0xce, "area_pointer": 0x750, "entrance_page": 0x751,
          "camera_page": 0x71a, "camera_x": 0x71c}
FAST = "c6-l16492-j16510-both-left"
CLOSE = "c9-l16493-j16512-both-left"


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def records(path):
    with path.open() as stream:
        yield from csv.DictReader(stream)


def compare(batch, native, trial, replay):
    info = json.loads((replay / "validation.json").read_text())
    trace = replay / "trace.csv"
    assert info["status"] == "complete" and digest(trace) == info["trace_sha256"]
    assert info["hashes"]["movie"] == batch["candidate_sha256"][f"{trial}.fm2"]
    observed = {int(row["frame"]): row for row in records(trace)}
    checked = set()
    for row in records(native / "trace.csv"):
        frame = int(row["frame"])
        if row["episode_id"] != trial:
            continue
        snapshot = bytes.fromhex(row["ram_hex"])
        assert all(snapshot[address] == int(observed[frame][field])
                   for field, address in FIELDS.items()), frame
        checked.add(frame)
    assert checked == {*range(16508, 16513), *range(16529, 16535)}
    return dict(directory=replay.name, hashes=info["hashes"], trace_sha256=info["trace_sha256"],
                comparisons=len(checked) * len(FIELDS),
                samples={frame: {key: int(observed[frame][key]) for key in FIELDS}
                         for frame in (16509, 16511, 16531, 16532, 16533)})


def main():
    result = {}
    for seed in PARENTS:
        native = OUT / f"phase-{seed}-001"
        job = json.loads((native / "run.json").read_text())
        assert job["status"] == "complete" and job["counters"]["control_replays"] == 1
        for name in ("milestones.csv", "trace.csv"):
            assert digest(native / name) == job["outputs_sha256"][name]
        events = [row for row in records(native / "milestones.csv") if row["episode_id"] != "baseline"]
        counts = Counter((row["milestone_id"], row["frame"]) for row in events)
        result[seed] = dict(commit=job["source"]["commit"], changed_histories=job["counters"]["episodes"] - 1,
                            counters=job["counters"], outputs_sha256=job["outputs_sha256"],
                            milestones={f"{event}@{frame}": count
                                        for (event, frame), count in sorted(counts.items())})
        trial, replay = ((CLOSE, "fceux-closest-floor-001") if seed == "e063"
                         else (FAST, "fceux-fast-floor-003"))
        result[seed]["fceux"] = compare(job, native, trial, OUT / replay)
    selected = Path(__file__).with_name("candidates") / "closest-floor.fm2"
    assert digest(selected) == result["e063"]["fceux"]["hashes"]["movie"]
    return result


if __name__ == "__main__":
    print(json.dumps(main(), indent=2))
