#!/usr/bin/env python3
"""Summarize the roof search and verify the selected original-start replays."""

import csv
import json

from search import BRANCH, END, HERE, OUT, digest


FIELDS = {
    "y": "y",
    "raw_x": "x_speed",
    "raw_y": "y_speed",
    "state": "state",
    "facing": "facing",
    "moving": "moving",
    "force": "x_force",
    "cache": "x_absolute",
    "collision": "collision",
    "side_timer": "side_timer",
}


def rows(path):
    with path.open(newline="") as stream:
        return list(csv.DictReader(stream))


def signed(value):
    return value - 256 if value >= 128 else value


def pose(row):
    return {
        "frame": int(row["frame"]),
        "x": float(row["x"]),
        **{key: int(row[key]) for key in FIELDS},
    }


def compare(run, paths, kind, frame, replay_name, movie_name):
    selected = next(
        row for row in paths if row["kind"] == kind and int(row["frame"]) == frame
    )
    first = next(row for row in paths if row["masks_hex"] == selected["masks_hex"])
    export = f"{first['kind']}-{first['frame']}-{first['rank']}.fm2"
    replay = OUT / f"fceux-{replay_name}-001"
    report = json.loads((replay / "validation.json").read_text())
    movie = HERE / "candidates" / f"{movie_name}.fm2"
    assert report["status"] == "complete"
    assert digest(movie) == report["hashes"]["movie"] == run["movie_sha256"][export]
    assert digest(replay / "trace.csv") == report["trace_sha256"]
    assert report["hashes"]["rom"] == run["hashes"]["rom"]

    trace = {int(row["frame"]): {k: int(v) for k, v in row.items()}
             for row in rows(replay / "trace.csv")}
    assert tuple(trace) == tuple(range(BRANCH, END + 1))
    observed = {}
    for current_frame, row in trace.items():
        fields = {key: row[field] for key, field in FIELDS.items()}
        fields["raw_x"] = signed(fields["raw_x"])
        fields["raw_y"] = signed(fields["raw_y"])
        x = 256 * row["x_page"] + row["x"] + row["x_sub"] / 256
        observed[current_frame] = dict(frame=current_frame, x=x, **fields)

    prefix_poses = {int(row["frame"]): pose(row) for row in paths
                    if selected["masks_hex"].startswith(row["masks_hex"])}
    for expected in prefix_poses.values():
        assert observed[expected["frame"]] == expected, expected
    clearance = next(
        row for row in observed.values()
        if row["x"] <= 958.9375 and row["raw_x"] < 0 and 56 <= row["y"] <= 63
    )
    return dict(
        hashes=report["hashes"],
        trace_sha256=report["trace_sha256"],
        compared_observations=len(prefix_poses),
        compared_values=len(prefix_poses) * (len(FIELDS) + 1),
        clearance=clearance,
        selected=pose(selected),
    )


def main():
    native = OUT / "beam-001"
    run = json.loads((native / "run.json").read_text())
    assert run["status"] == "complete" and run["compared_frames"] == END - BRANCH
    for name, expected in run["csv_sha256"].items():
        assert digest(native / name) == expected
    layers = rows(native / "layers.csv")
    assert [int(row["frame"]) for row in layers] == list(range(BRANCH + 1, END + 1))
    assert int(layers[-1]["expanded"]) == run["expansions"]
    counts = {
        field: sum(int(row[field]) for row in layers)
        for field in ("eligible_unique", "clearances", "corrections", "supports",
                      "conditional_supports")
    }
    assert counts["supports"] > 0 and counts["conditional_supports"] == 0
    paths = rows(native / "paths.csv")
    best = min(
        (row for row in paths if row["kind"] == "support"),
        key=lambda row: (float(row["deadline_x"]), int(row["raw_x"])),
    )
    support = compare(run, paths, "support", int(best["frame"]), "support", "right-pipe-landing")
    corner = compare(run, paths, "clearance", 7660, "corner", "corner-descent")
    assert support["clearance"]["frame"] == 7644 and corner["clearance"]["frame"] == 7660
    return dict(
        source=run["source"], hashes=run["hashes"], csv_sha256=run["csv_sha256"],
        expansions=run["expansions"], parent_restore_comparisons=run["compared_frames"],
        observations=counts, exported_movies=len(run["movie_sha256"]),
        best_optimistic_x_7710=float(best["deadline_x"]), gate_max_x=812.9375,
        replays=dict(support=support, corner=corner),
    )


if __name__ == "__main__":
    print(json.dumps(main(), indent=2))
