#!/usr/bin/env python3
"""Verify and compact the stock NES 8-2 stair hop observations."""

from collections import Counter
import csv
from hashlib import file_digest
import json
from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
LOCAL = ROOT / "local/experiments/E159"
SELECTED = {
    "deep": ("a2-r12369n1-l2", "deep-foot", (12377, 12378)),
    "top": ("a4-r12367n8-l0", "early-top", (12372,)),
}


def digest(path):
    with path.open("rb") as stream:
        return file_digest(stream, "sha256").hexdigest()


def rows(path):
    with path.open(newline="") as stream:
        yield from csv.DictReader(stream)


def point(ram):
    return dict(x=ram[0x6D] * 256 + ram[0x86] + ram[0x400] / 256, y=ram[0xCE],
                state=ram[0x1D], raw_speed=ram[0x57], collision_mask=ram[0x490],
                lower_bill_x=ram[0x6F] * 256 + ram[0x88] + ram[0x402] / 256)


def collect():
    native = LOCAL / "hop-001"
    manifest = native / "run.json"
    report = json.loads(manifest.read_text())
    trace, milestones = native / "trace.csv", native / "milestones.csv"
    assert report["status"] == "complete" and report["counters"]["control_replays"] == 1
    assert report["counters"]["episodes"] == 911
    for path in (trace, milestones):
        assert digest(path) == report["outputs_sha256"][path.name]
    events = Counter(row["milestone_id"] for row in rows(milestones) if row["episode_id"] != "baseline")
    assert events == {"inward-foot": 49, "inside-ground": 38, "top": 712}
    wanted = {entry[0] for entry in SELECTED.values()}
    source = {key: {} for key in wanted}
    for row in rows(trace):
        if row["episode_id"] in wanted:
            source[row["episode_id"]][int(row["frame"])] = bytes.fromhex(row["ram_hex"])

    verified = {}
    runtime = json.loads((ROOT / "toolchain.json").read_text())
    for label, (episode, basename, frames) in SELECTED.items():
        folder = LOCAL / f"fceux-{label}-001"
        validation = folder / "validation.json"
        evidence = json.loads(validation.read_text())
        movie = HERE / f"candidates/{basename}.fm2"
        assert evidence["status"] == "complete" and evidence["hashes"]["movie"] == digest(movie)
        assert evidence["hashes"]["emulator"] == runtime["fceux"]["binary_sha256"]
        assert evidence["hashes"]["rom"] == runtime["baseline"]["rom_file_sha256"]
        assert evidence["trace_sha256"] == digest(folder / "trace.csv")
        observed = {int(row["frame"]): bytes.fromhex(row["ram_hex"]) for row in rows(folder / "trace.csv")}
        assert list(observed) == list(range(12360, 12401))
        assert observed == source[episode]
        assert all(observed[frame][0x17] == 51 and observed[frame][0xD0] == 184 for frame in frames)
        verified[label] = dict(episode=episode, movie=str(movie.relative_to(HERE)),
                               movie_sha256=digest(movie), matching_full_ram_frames=len(observed),
                               validation_sha256=digest(validation), trace_sha256=evidence["trace_sha256"],
                               checkpoints={frame: point(observed[frame]) for frame in frames})

    model = LOCAL / "steer.json"
    bounds = json.loads(model.read_text())
    assert sum(row["updates"] for row in bounds["searches"]) == 477576
    assert not any(row["reaches_left_probe"] for row in bounds["searches"])
    assert bounds["searches"][1]["best"]["x"] == verified["deep"]["checkpoints"][12377]["x"]
    bill_path = LOCAL / "bill-window.json"
    bill = json.loads(bill_path.read_text())
    assert bill["latest_suitable_rightward_shot"]["latest_rightward_launch"] == 12214
    assert bill["earliest_granted_flight"] == 12217 and bill["max_x_on_latest_flight"] == 3091.0625
    return dict(native=dict(source=report["source"], manifest_sha256=digest(manifest),
                            counters=report["counters"], events=dict(events)),
                pinned_replays=verified, steering_model_sha256=digest(model), steering=bounds,
                bill_window_sha256=digest(bill_path), bill_window=bill)


if __name__ == "__main__":
    print(json.dumps(collect(), indent=2))
