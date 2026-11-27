#!/usr/bin/env python3
"""Verify E105's fixed trials, replayed fish contact, return and model."""
import csv
from collections import Counter
import json
from pathlib import Path

from fish import OUT
from verify import digest


HERE = Path(__file__).resolve().parent
BOUNCE = "x3372-j16470-h19-p1"
RETURN = "high-left-b16501-j0h0p0"


def rows(path):
    with path.open(newline="") as stream:
        yield from csv.DictReader(stream)


def native(name, expected):
    path = OUT / f"{name}-001"
    manifest = json.loads((path / "run.json").read_text())
    assert manifest["status"] == "complete"
    assert manifest["distinct_movie_count"] == expected + 1
    assert manifest["counters"]["control_replays"] == 1
    for name in ("trace.csv", "milestones.csv"):
        assert digest(path / name) == manifest["outputs_sha256"][name]
    return path, manifest


def signed(value):
    return value - 256 if value >= 128 else value


def position(ram, slot=-1):
    return (ram[0x6e + slot] * 256 + ram[0x87 + slot]
            + ram[0x401 + slot] / 256)


def checkpoint(ram):
    return dict(x=position(ram), y=ram[0xce], speed=signed(ram[0x57]),
                y_speed=signed(ram[0x9f]), state=ram[0x1d], engine=ram[0x0e],
                camera=256 * ram[0x71a] + ram[0x71c],
                area_pointer=ram[0x750], entrance=ram[0x751],
                fish_x=position(ram, 0), fish_y=ram[0xcf],
                fish_speed=signed(ram[0x58]), fish_state=ram[0x1e])


def replay(name, native_path, native_report, trial, frames, retained=None):
    path = OUT / f"fceux-{name}-001"
    manifest = json.loads((path / "validation.json").read_text())
    assert manifest["status"] == "complete"
    assert digest(path / "trace.csv") == manifest["trace_sha256"]
    assert manifest["hashes"]["movie"] == native_report["candidate_sha256"][f"{trial}.fm2"]
    if retained is not None:
        assert manifest["hashes"]["movie"] == digest(retained)
    observed = {int(row["frame"]): bytes.fromhex(row["ram_hex"]) for row in rows(path / "trace.csv")}
    compared = 0
    for row in rows(native_path / "trace.csv"):
        if row["episode_id"] != trial:
            continue
        frame = int(row["frame"])
        assert bytes.fromhex(row["ram_hex"]) == observed[frame], frame
        compared += 2048
    assert compared > 0
    return observed, dict(hashes=manifest["hashes"], trace_sha256=manifest["trace_sha256"],
                          compared_ram_bytes=compared,
                          checkpoints={f: checkpoint(observed[f]) for f in frames})


def events_for(path):
    return [row for row in rows(path / "milestones.csv") if row["episode_id"] != "baseline"]


def main():
    scout, scout_report = native("scout", 640)
    approach, approach_report = native("approach", 912)
    returns, return_report = native("returns", 900)
    all_births = events_for(scout)
    first_fish = [r for r in all_births if r["milestone_id"] == "birth_slot_0"]
    assert len(first_fish) == 640
    closer = [checkpoint(bytes.fromhex(row["ram_hex"])) for row in first_fish if row["frame"] == "16442"
              and bytes.fromhex(row["ram_hex"])[0x58] == 16]
    assert len(closer) == 50
    assert Counter(int(row["fish_x"]) for row in closer) == {3369: 13, 3370: 25, 3371: 9, 3372: 3}
    assert {int(row["fish_x"]) - int(row["x"]) for row in closer} == {80}

    approaches = events_for(approach)
    counts = Counter(row["milestone_id"] for row in approaches)
    bounces = {r["episode_id"] for r in approaches if r["milestone_id"] == "stomp"}
    assert counts["near_birth"] == 912 and len(bounces) == 37
    water_loads = {r["episode_id"]: int(r["frame"]) for r in approaches if r["milestone_id"] == "water_loaded"}
    assert all(water_loads[key] == 16512 for key in bounces)

    return_events = events_for(returns)
    return_counts = Counter(row["milestone_id"] for row in return_events)
    assert return_counts == {"stomp": 900, "water_loaded": 875}
    deadline = []
    for row in rows(returns / "trace.csv"):
        if row["episode_id"] == "baseline" or row["frame"] != "16548":
            continue
        ram = bytes.fromhex(row["ram_hex"])
        if (ram[0x0e], ram[0x750], ram[0x751]) == (8, 2, 0):
            deadline.append((position(ram), row["episode_id"]))
    assert len(deadline) == 875 and min(deadline) == (3437.3125, RETURN)

    _, near = replay("bounce", approach, approach_report, BOUNCE, (16442, 16493, 16494, 16512))
    played, tail = replay("return", returns, return_report, RETURN, (16442, 16494, 16521, 16548, 16745),
                          HERE / "candidates/earlier-bounce-return.fm2")
    assert near["checkpoints"][16494]["fish_state"] == 32
    assert near["checkpoints"][16494]["y_speed"] == -3
    assert near["checkpoints"][16512]["area_pointer"] == 2
    assert tail["checkpoints"][16548]["x"] == 3437.3125
    assert not any(ram[0x74e] == 0 and ram[0x75f] == 7 and ram[0x75c] == 3
                   for ram in played.values())
    model = json.loads((OUT / "bound.json").read_text())
    assert model["free_grounding"]["minimum_loaded_x"] == 3400.75
    assert model["measured_fall"]["minimum_loaded_x"] == 3410.75
    assert model["measured_fall"]["earliest_lower_floor_frame"] == 16520
    assert not model["measured_fall"]["mouth_possible"]

    print(json.dumps(dict(
        native_runs={name: dict(source_commit=manifest["source"]["commit"], counters=manifest["counters"],
                                hashes=manifest["hashes_sha256"],
                                observation_hashes={p: manifest["outputs_sha256"][p]
                                                    for p in ("trace.csv", "milestones.csv")})
                     for name, manifest in (("scout", scout_report), ("approach", approach_report),
                                            ("return", return_report))},
        closer_births={"total": 50, "spawn_x": dict(sorted(Counter(int(r["fish_x"]) for r in closer).items()))},
        approach_events=dict(counts), return_events=dict(return_counts), loaded_x_on_16548=3437.3125,
        model=model, model_sha256=digest(HERE / "bound.py"),
        fceux=dict(closer_bounce=near, closest_return=tail),
    ), indent=2))


if __name__ == "__main__":
    main()
