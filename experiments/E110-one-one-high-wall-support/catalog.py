#!/usr/bin/env python3
"""Catalog the 1-1 bonus-room trials and pinned FCEUX comparisons."""

from collections import Counter
import csv
from hashlib import file_digest
import json

from scout import HERE, OUT


RUN = OUT / "scout-001"
FIELDS = {"x_page": 0x6D, "x": 0x86, "x_sub": 0x400, "y": 0xCE,
          "x_speed": 0x57, "x_force": 0x705, "x_absolute": 0x700,
          "y_speed": 0x9F, "state": 0x1D, "engine": 0x0E, "collision": 0x490,
          "side_timer": 0x785, "facing": 0x33, "moving": 0x45}
REPLAYS = {
    "wall": ("coast-663-direct-1", "high-wall-jump.fm2"),
    "shelf": ("force-both-a706h6", "earliest-shelf.fm2"),
}


def digest(path):
    with path.open("rb") as stream:
        return file_digest(stream, "sha256").hexdigest()


def rows(path):
    with path.open(newline="") as stream:
        yield from csv.DictReader(stream)


def pose(raw):
    ram = bytes.fromhex(raw["ram_hex"])
    out = {field: ram[address] for field, address in FIELDS.items()}
    x = 256 * out["x_page"] + out["x"] + out["x_sub"] / 256
    return dict(trial=raw["episode_id"], frame=int(raw["frame"]), position=x, **out)


def compare(run, replay, trial, file_name, observed):
    path = OUT / f"fceux-{replay}-001"
    report = json.loads((path / "validation.json").read_text())
    trace = {int(row["frame"]): row for row in rows(path / "trace.csv")}
    movie = HERE / "candidates" / file_name
    assert report["status"] == "complete"
    assert digest(movie) == report["hashes"]["movie"] == run["candidate_sha256"][f"{trial}.fm2"]
    assert digest(path / "trace.csv") == report["trace_sha256"]
    for frame, expected in observed.items():
        assert all(int(trace[frame][key]) == expected[key] for key in FIELDS), frame
    events = [frame for frame, row in trace.items() if int(row["engine"]) == 2]
    assert not events
    return dict(trial=trial, hashes=report["hashes"], trace_sha256=report["trace_sha256"],
                comparison_frames=len(observed), comparisons=len(observed) * len(FIELDS))


def main():
    run = json.loads((RUN / "run.json").read_text())
    assert run["status"] == "complete" and run["counters"]["control_replays"] == 1
    for name in ("trace.csv", "milestones.csv"):
        assert digest(RUN / name) == run["outputs_sha256"][name]
    selected = {label: {} for label, _ in REPLAYS.values()}
    control = "continuous-left-direct-1"
    selected[control] = {}
    records, pipe_deadline = Counter(), []
    for raw in rows(RUN / "trace.csv"):
        if raw["episode_id"] in selected:
            point = pose(raw)
            selected[raw["episode_id"]][point["frame"]] = point
        if raw["episode_id"] != "baseline" and int(raw["frame"]) == 765:
            pipe_deadline.append(pose(raw))
    baseline = {}
    for raw in rows(RUN / "milestones.csv"):
        point = pose(raw)
        trial, frame, kind = point["trial"], point["frame"], raw["milestone_id"]
        if trial == "baseline":
            baseline[kind] = frame
        else:
            records[kind, frame] += 1
        if trial in selected:
            assert selected[trial].get(frame, point) == point
            selected[trial][frame] = point
    assert baseline == {"bottom": 689, "shelf": 707, "pipe": 766}
    assert all(kind != "pipe" for kind, frame in records) and records["wall", 673] == 72
    assert min(frame for kind, frame in records if kind == "shelf") == 719
    high = selected[REPLAYS["wall"][0]]
    assert (high[673]["position"], high[673]["y"], high[673]["state"]) == (13.9375, 112, 0)
    assert (high[674]["position"], high[674]["y"], high[674]["state"]) == (14, 108, 1)
    alternate = selected[REPLAYS["shelf"][0]]
    assert (alternate[704]["position"], alternate[704]["y"], alternate[704]["x_speed"]) == (
        45.875, 176, 24
    )
    return dict(
        source=run["source"], counters=run["counters"], baseline=baseline,
        changed_milestones={f"{kind}/{frame}": count for (kind, frame), count in sorted(records.items())},
        best_deadline_position=max(pipe_deadline, key=lambda point: point["position"]),
        observations=dict(high_wall=[high[frame] for frame in (672, 673, 674)],
                          runoff=[alternate[frame] for frame in (673, 674, 704, 719)],
                          no_coast=[selected[control][frame] for frame in (672, 673, 674)]),
        replays={k: compare(run, k, trial, file_name, selected[trial])
                 for k, (trial, file_name) in REPLAYS.items()},
    )


if __name__ == "__main__":
    print(json.dumps(main(), indent=2))
