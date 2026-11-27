#!/usr/bin/env python3
"""Check the run-off force model, support bounds and FCEUX replay."""

from collections import Counter
import csv
from hashlib import sha256
import json
from pathlib import Path
import re

from late_hop import OUT, PREPARATIONS
from no_hop import GROUPS, START


SELECTED = "f208-b7625-w9-p0"
FIELDS = {"x_page": 0x6d, "x": 0x86, "x_sub": 0x400, "x_speed": 0x57,
          "x_force": 0x705, "x_absolute": 0x700, "facing": 0x33, "moving": 0x45,
          "state": 0x1d, "y": 0xce, "area_pointer": 0x750, "entrance_page": 0x751,
          "camera_page": 0x71a, "camera_x": 0x71c}


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def rows(path):
    with path.open() as stream:
        yield from csv.DictReader(stream)


def point(row):
    x = 256 * int(row["x_page"]) + int(row["x"]) + int(row["x_sub"]) / 256
    speed = int(row["speed"])
    return dict(trial=row["episode_id"], frame=int(row["frame"]), x=x, y=int(row["y"]),
                signed_speed=speed if speed < 128 else speed - 256)


def project(state):
    return state["x"] - 2.5 * (7710 - state["frame"])


def summarize(path):
    report = json.loads((path / "run.json").read_text())
    assert report["status"] == "complete" and report["counters"]["control_replays"] == 1
    for name in ("milestones.csv", "trace.csv"):
        assert digest(path / name) == report["outputs_sha256"][name]
    events = [row for row in rows(path / "milestones.csv") if row["episode_id"] != "baseline"]
    supports = [point(row) for row in events if row["milestone_id"] in {"right_pipe", "lower"}]
    best = min(supports, key=project)
    assert project(best) > 812.9375
    return dict(commit=report["source"]["commit"], counters=report["counters"],
                trace_sha256=report["outputs_sha256"]["trace.csv"],
                milestone_counts=dict(Counter(row["milestone_id"] for row in events)),
                best_support={**best, "optimistic_x_on_7710": project(best)})


def compare_phases(path, selected_rows):
    verified = 0
    pattern = re.compile(r"f(\d+)-b(\d+)-w\d+-p\d+")
    for row in rows(path / "trace.csv"):
        trial, frame = row["episode_id"], int(row["frame"])
        match = pattern.fullmatch(trial)
        if match is None:
            continue
        force, brake = map(int, match.groups())
        if frame == brake - 1 or trial == SELECTED:
            ram = bytes.fromhex(row["ram_hex"])
            if trial == SELECTED:
                selected_rows[frame] = ram
        if frame == brake - 1:
            x = ram[0x6d] * 256 + ram[0x86] + ram[0x400] / 256
            assert (x, ram[0x57], ram[0x705]) == (882.0625 + 2.5 * (frame - START), 40, force)
            verified += 1
    return verified


def main():
    results = {key: summarize(OUT / f"late-{key}-001") for key in PREPARATIONS}
    selected_rows = {}
    for group in GROUPS:
        path = OUT / f"no-hop-{group}-001"
        result = summarize(path)
        result["confirmed_phase_predictions"] = compare_phases(path, selected_rows)
        assert result["confirmed_phase_predictions"] == result["counters"]["episodes"] - 1
        results[f"no-hop-{group}"] = result
    native = OUT / "no-hop-late-001"
    for row in rows(native / "milestones.csv"):
        if row["episode_id"] == SELECTED:
            selected_rows[int(row["frame"])] = bytes.fromhex(row["ram_hex"])
    replay = OUT / "fceux-drop-002"
    info = json.loads((replay / "validation.json").read_text())
    retained = Path(__file__).with_name("candidates") / "roof-drop.fm2"
    report = json.loads((native / "run.json").read_text())
    assert info["status"] == "complete" and info["hashes"]["movie"] == digest(retained)
    assert info["hashes"]["movie"] == report["candidate_sha256"][f"{SELECTED}.fm2"]
    assert info["trace_sha256"] == digest(replay / "trace.csv")
    observed = {int(row["frame"]): row for row in rows(replay / "trace.csv")}
    for frame, ram in selected_rows.items():
        assert all(int(observed[frame][field]) == ram[address]
                   for field, address in FIELDS.items()), frame
    results["fceux"] = dict(hashes=info["hashes"], trace_sha256=info["trace_sha256"],
                             comparisons=len(selected_rows) * len(FIELDS),
                             samples={frame: {field: int(observed[frame][field]) for field in FIELDS}
                                      for frame in (7624, 7633, 7643, 7661)})
    return results


if __name__ == "__main__":
    print(json.dumps(main(), indent=2))
