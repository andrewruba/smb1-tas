#!/usr/bin/env python3
"""Check stock NES airborne camera and floor observations against the model."""

import csv
import json

from screen import BRANCH, END, FLOOR, HERE, MOVIE_SHA, OUT, ROOT, camera_x, config, digest, movement


def rows(path):
    with path.open(newline="") as stream:
        yield from csv.DictReader(stream)


def observations(path, episode=None):
    return {int(row["frame"]): bytes.fromhex(row["ram_hex"]) for row in rows(path)
            if episode is None or row["episode_id"] == episode}


def main():
    model_path = OUT / "model.json"
    model = json.loads(model_path.read_text())
    source = OUT / "air-001"
    manifest = source / "run.json"
    run = json.loads(manifest.read_text())
    assert run["status"] == "complete"
    assert run["config"] == config(model["leaders"])
    assert run["counters"]["episodes"] == 25 and run["counters"]["control_replays"] == 1
    for name in ("trace.csv", "milestones.csv"):
        assert digest(source / name) == run["outputs_sha256"][name]
    milestones = {(r["episode_id"], r["milestone_id"]): r for r in rows(source / "milestones.csv")}
    for index, lead in enumerate(model["leaders"], 1):
        episode = f"air{index:02d}"
        floor = milestones[(episode, "floor")]
        ram = bytes.fromhex(floor["ram_hex"])
        assert int(floor["frame"]) == FLOOR
        assert movement(ram) == (lead["x_ticks"], lead["raw_speed"], lead["force"])
        loaded = milestones[(episode, "water-loaded")]
        assert int(loaded["frame"]) < FLOOR
        assert (ram[0x750], ram[0x751]) == (2, 0)

    toolchain = json.loads((ROOT / "toolchain.json").read_text())
    witnesses = (
        ("air01", "closest-loaded-floor.fm2", "near"),
        ("air13", "airborne-recross.fm2", "recross"),
    )
    replays = {}
    for episode, filename, label in witnesses:
        path = HERE / "candidates" / filename
        folder = OUT / f"fceux-{label}-001"
        verify = json.loads((folder / "validation.json").read_text())
        assert verify["status"] == "complete"
        assert digest(path) == verify["hashes"]["movie"] == run["candidate_sha256"][episode + ".fm2"]
        assert verify["hashes"]["emulator"] == toolchain["fceux"]["binary_sha256"]
        assert verify["hashes"]["rom"] == toolchain["baseline"]["rom_file_sha256"]
        assert verify["trace_sha256"] == digest(folder / "trace.csv")
        pinned = observations(folder / "trace.csv")
        native = observations(source / "trace.csv", episode)
        assert len(native) == END - BRANCH and all(pinned[f] == ram for f, ram in native.items())
        replays[label] = dict(hashes=verify["hashes"], trace_sha256=verify["trace_sha256"],
                              matched_full_ram_observations=len(native),
                              maximum_x=max(movement(ram)[0] for ram in pinned.values()) / 16,
                              loaded_frame=int(milestones[(episode, "water-loaded")]["frame"]),
                              candidate=model["leaders"][int(episode[3:]) - 1])
        if label == "recross":
            recross = [(movement(pinned[f])[0] / 16, camera_x(pinned[f]), pinned[f][0x750], pinned[f][0x1D])
                       for f in range(16515, 16519)]
            assert recross == [(3455.9375, 3343, 101, 1), (3456.0, 3344, 101, 1),
                               (3455.9375, 3344, 101, 1), (3456.0, 3345, 2, 1)]
            replays[label]["recross"] = recross
    return dict(parent_movie_sha256=MOVIE_SHA, model_sha256=digest(model_path),
                model={key: item for key, item in model.items() if key != "leaders"},
                native=dict(manifest_sha256=digest(manifest), counters=run["counters"],
                            trace_sha256=run["outputs_sha256"]["trace.csv"]), replays=replays)


if __name__ == "__main__":
    print(json.dumps(main(), indent=2))
