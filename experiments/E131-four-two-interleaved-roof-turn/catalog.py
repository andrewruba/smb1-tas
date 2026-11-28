#!/usr/bin/env python3
"""Verify the compact stock NES warp-roof turn evidence."""

from collections import Counter
import csv
import json

from screen import HERE, MOVIE_SHA, OUT, ROOT, config, digest, pose


def read(path):
    return json.loads(path.read_text())


def rows(path):
    with path.open(newline="") as stream:
        yield from csv.DictReader(stream)


def main():
    model = OUT / "drop-model.json"
    report = read(model)
    folder = OUT / "drop-001"
    manifest = folder / "run.json"
    run = read(manifest)
    assert run["status"] == "complete"
    assert run["config"] == config(report["leaders"])
    assert run["counters"]["episodes"] == len(report["leaders"]) + 1
    assert run["counters"]["control_replays"] == 1
    for name in ("trace.csv", "milestones.csv"):
        assert digest(folder / name) == run["outputs_sha256"][name]
    milestones = {(row["episode_id"], row["milestone_id"]): row for row in rows(folder / "milestones.csv")}
    counts = Counter(f"{milestone}/{row['frame']}" for (episode, milestone), row in milestones.items()
                     if episode != "baseline")
    for index, lead in enumerate(report["leaders"], 1):
        episode = f"drop{index:02d}"
        release = milestones[(episode, "first-drop")]
        support = milestones[(episode, "right-support")]
        x, horizontal, state, y, *_ = pose(bytes.fromhex(support["ram_hex"]))
        assert int(release["frame"]) == lead["release"] and int(support["frame"]) == lead["frame"]
        assert (x, horizontal[0], horizontal[1], state, y) == (lead["x_ticks"], lead["raw_speed"], lead["force"], 0, 128)

    toolchain = read(ROOT / "toolchain.json")
    witnesses = (
        ("drop01", "first-ranked-drop.fm2", "drop"),
        ("drop28", "earlier-clean-drop.fm2", "early"),
    )
    replays = {}
    for witness, filename, label in witnesses:
        movie = HERE / "candidates" / filename
        assert digest(movie) == run["candidate_sha256"][witness + ".fm2"]
        pinned_folder = OUT / f"fceux-{label}-001"
        validation = read(pinned_folder / "validation.json")
        assert validation["status"] == "complete"
        assert validation["hashes"]["movie"] == digest(movie)
        assert validation["hashes"]["rom"] == toolchain["baseline"]["rom_file_sha256"]
        assert validation["hashes"]["emulator"] == toolchain["fceux"]["binary_sha256"]
        assert validation["trace_sha256"] == digest(pinned_folder / "trace.csv")
        pinned = {int(row["frame"]): row["ram_hex"] for row in rows(pinned_folder / "trace.csv")}
        native = {int(row["frame"]): row["ram_hex"] for row in rows(folder / "trace.csv")
                  if row["episode_id"] == witness}
        assert len(native) == 41 and all(pinned[frame] == ram for frame, ram in native.items())
        support = report["leaders"][int(witness[4:]) - 1]
        replays[label] = dict(hashes=validation["hashes"], trace_sha256=validation["trace_sha256"],
                              matching_full_ram_observations=len(native), support=support)
    return dict(parent_movie_sha256=MOVIE_SHA, model_sha256=digest(model),
                model={key: item for key, item in report.items() if key != "leaders"},
                native=dict(manifest_sha256=digest(manifest), counts=dict(sorted(counts.items())),
                            counters=run["counters"], trace_sha256=run["outputs_sha256"]["trace.csv"]),
                replays=replays)


if __name__ == "__main__":
    print(json.dumps(main(), indent=2))
