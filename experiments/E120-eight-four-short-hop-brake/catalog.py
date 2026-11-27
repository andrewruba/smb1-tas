#!/usr/bin/env python3
"""Verify archived fish-room floor, steering and pipe-return observations."""

from collections import Counter
import csv
import json

import returning
from scout import BRAKES, HERE, OUT, config, digest


FLOOR_ID = "p00-both-h4"
RETURN_ID = "left-right-h6-c1-down"


def read(path):
    return json.loads(path.read_text())


def rows(path):
    with path.open(newline="") as stream:
        yield from csv.DictReader(stream)


def point(frame, ram):
    speed = ram[0x57]
    return dict(frame=frame, x=ram[0x6D] * 256 + ram[0x86] + ram[0x400] / 256,
                y=ram[0xCE], raw_x=speed if speed < 128 else speed - 256, force=ram[0x705],
                cache=ram[0x700], facing=ram[0x33], state=ram[0x1D], engine=ram[0x0E],
                down=ram[0x0B] & 4, pointer=ram[0x750], entrance=ram[0x751], area_type=ram[0x74E])


def observations(path, trial=None):
    return {int(r["frame"]): bytes.fromhex(r["ram_hex"]) for r in rows(path)
            if trial is None or r["episode_id"] == trial}


def batch(folder, expected_config, counters):
    path = folder / "run.json"
    report = read(path)
    assert report["status"] == "complete" and report["config"] == expected_config
    assert tuple(report["counters"][k] for k in ("episodes", "control_replays", "emulated_frames",
                                                "comparison_frames")) == counters
    for name in ("milestones.csv", "trace.csv"):
        assert digest(folder / name) == report["outputs_sha256"][name]
    counts, early_running = Counter(), []
    for row in rows(folder / "milestones.csv"):
        if row["episode_id"] == "baseline":
            continue
        label, frame = row["milestone_id"], int(row["frame"])
        counts[f"{label}/{frame}"] += 1
        if label == "loaded-running-floor" and frame <= 16531:
            early_running.append(dict(trial=row["episode_id"], **point(frame, bytes.fromhex(row["ram_hex"]))))
    return dict(manifest_sha256=digest(path), source=report["source"], counters=report["counters"],
                hashes=report["hashes_sha256"], outputs=report["outputs_sha256"],
                changed_milestones=dict(sorted(counts.items())), early_running=early_running)


def verify(label, native_folder, trial, candidate, frames, count):
    folder = OUT / f"fceux-{label}"
    manifest = read(native_folder / "run.json")
    report = read(folder / "validation.json")
    assert report["status"] == "complete" and digest(folder / "trace.csv") == report["trace_sha256"]
    assert digest(candidate) == report["hashes"]["movie"] == manifest["candidate_sha256"][f"{trial}.fm2"]
    measured = observations(folder / "trace.csv")
    native = observations(native_folder / "trace.csv", trial)
    assert len(native) == count and all(len(ram) == 2048 and measured[f] == ram for f, ram in native.items())
    return dict(hashes=report["hashes"], trace_sha256=report["trace_sha256"], overlap=len(native),
                checkpoints=[point(f, measured[f]) for f in frames]), measured


def main():
    scout = {str(i): batch(OUT / f"brake-{i}-001", config(i), (961, 1, 149151, 138)) for i in BRAKES}
    run_dir = OUT / "return-001"
    continuation = batch(run_dir, returning.config(), (221, 1, 59377, 193))
    assert [row["trial"] for batch_result in scout.values() for row in batch_result["early_running"]] == [FLOOR_ID]
    floor, _ = verify("floor-001", OUT / "brake-16491-001", FLOOR_ID, returning.MOVIE,
                      (16515, 16529, 16530, 16531, 16532), 5)
    best, pinned = verify("return-002", run_dir, RETURN_ID, HERE / "candidates/closest-return.fm2",
                          (16531, 16532, 16533, 16542, 16543, 16548, 16549, 16550, 16720), 15)
    assert next(f for f, ram in pinned.items() if (ram[0x0E], ram[0x750], ram[0x751]) == (3, 2, 0)) == 16550
    assert next(f for f, ram in pinned.items() if (ram[0x0E], ram[0x74E], ram[0x6D], ram[0x86]) == (8, 0, 0, 56)) == 16720
    right_prep = observations(run_dir / "trace.csv", "right-h6-c0-down")
    direct = observations(run_dir / "trace.csv", "direct-h6-c0-down")
    right = point(16532, right_prep[16532])
    assert (right["raw_x"], right["facing"]) == (-24, 1)
    gate = point(16548, pinned[16548])
    assert (gate["x"], gate["y"], gate["down"]) == (3407.8125, 80, 4)
    return dict(scout=scout, continuation=continuation, floor_replay=floor, return_replay=best,
                right_preparation=right, direct_jump_gate=point(16548, direct[16548]))


if __name__ == "__main__":
    print(json.dumps(main(), indent=2))
