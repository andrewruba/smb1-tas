#!/usr/bin/env python3
"""Check the selected E225 observations against the original-start replay."""

import argparse
import csv
import json

from landing import HERE, OUT, ROOF, ROOT, check_pins, harness, qualifies, scout_config


SELECTED = "direct-roof"
MOVIE = HERE / "candidates/direct-roof.fm2"


def rows(path):
    with path.open(newline="") as stream:
        yield from csv.DictReader(stream)


def pose(frame, b):
    return {"frame": frame, "x": b[0x6D] * 256 + b[0x86] + b[0x400] / 256,
            "y": b[0xCE], "state": b[0x1D], "raw_speed": b[0x57], "cached_speed": b[0x700],
            "force": b[0x705], "camera": b[0x71A] * 256 + b[0x71C], "side_timer": b[0x785]}


def native():
    folder = OUT / "scout-001"
    manifest, trace, milestones = (folder / name for name in ("run.json", "trace.csv", "milestones.csv"))
    report = json.loads(manifest.read_text())
    assert report["status"] == "complete" and report["config"] == scout_config()
    assert report["counters"] == {"episodes": 5, "control_replays": 1, "emulated_frames": 4442,
                                  "comparison_frames": 156}
    for path in (trace, milestones):
        assert report["outputs_sha256"][path.name] == harness.sha(path)
    assert report["candidate_sha256"][MOVIE.name] == harness.sha(MOVIE)
    histories = {trial["id"]: {} for trial in report["config"]["trials"]}
    for row in rows(trace):
        if row["episode_id"] in histories:
            histories[row["episode_id"]][int(row["frame"])] = bytes.fromhex(row["ram_hex"])
    crossings = {row["episode_id"]: int(row["frame"]) for row in rows(milestones)
                 if row["milestone_id"] == "wall-crossing"}
    data = {}
    for name, samples in histories.items():
        floor = next(f for f, b in samples.items() if f >= 3520 and (b[0xCE], b[0x1D], b[0x57]) == (128, 0, 40))
        assert floor == 3522 and not qualifies(samples[ROOF])
        data[name] = {"running_floor": pose(floor, samples[floor]), "seam": pose(3570, samples[3570]),
                      "ceiling_floor": pose(3577, samples[3577]), "first_wall_crossing": crossings.get(name),
                      "at_3662": pose(ROOF, samples[ROOF])}
    lead = data[SELECTED]["at_3662"]
    assert (lead["x"], lead["y"], lead["raw_speed"], lead["camera"]) == (2796.3125, 32, 40, 2669)
    return {"manifest_sha256": harness.sha(manifest), "trace_sha256": harness.sha(trace),
            "source": report["source"], "counters": report["counters"], "qualifying_pipe_continuations": 0,
            "cases": data}, histories[SELECTED]


def pinned(samples):
    folder = OUT / "fceux-direct-roof-001"
    report = json.loads((folder / "validation.json").read_text())
    trace = folder / "trace.csv"
    toolchain = json.loads((ROOT / "toolchain.json").read_text())
    assert report["status"] == "complete" and report["trace_sha256"] == harness.sha(trace)
    assert report["hashes"]["movie"] == harness.sha(MOVIE)
    assert report["hashes"]["emulator"] == toolchain["fceux"]["binary_sha256"]
    assert report["hashes"]["rom"] == toolchain["baseline"]["rom_file_sha256"]
    saved = {int(row["frame"]): bytes.fromhex(row["ram_hex"]) for row in rows(trace)}
    assert all(saved[frame] == b for frame, b in samples.items())
    return {"trace_sha256": report["trace_sha256"], "hashes": report["hashes"],
            "matched_full_ram_samples": len(samples),
            "observations": [pose(frame, saved[frame]) for frame in (3506, 3522, 3570, 3577, 3603, ROOF)]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--native-only", action="store_true")
    args = parser.parse_args()
    check_pins()
    scout, samples = native()
    data = {"experiment": "E225", "native": scout, "selected_movie_sha256": harness.sha(MOVIE)}
    if not args.native_only:
        data["fceux"] = pinned(samples)
    print(json.dumps(data, indent=2))


if __name__ == "__main__":
    main()
