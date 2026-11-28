#!/usr/bin/env python3
"""Check the selected 4-2 roof jump against its first-support model."""

from collections import Counter
import csv
import json
from pathlib import Path

from scout import BRANCH, END, OUT, ROOT, roof


HERE = Path(__file__).resolve().parent
WITNESS = "j7590-a17-p66-l7617"


def rows(path):
    with path.open(newline="") as stream:
        yield from csv.DictReader(stream)


def point(row):
    ram = bytes.fromhex(row["ram_hex"])
    raw_speed = int.from_bytes(ram[0x57:0x58], signed=True)
    return dict(frame=int(row["frame"]), x_ticks=roof.position(ram), y=ram[0xCE],
                y_high=ram[0xB5], raw_speed=raw_speed, force=ram[0x705],
                camera=ram[0x71A] * 256 + ram[0x71C], warp_control=ram[0x6D6])


def replay(run, scout):
    movie = HERE / "candidates" / "prelock-pipe-support.fm2"
    pin = OUT / "fceux-prelock-pipe-support-001"
    validation, trace = pin / "validation.json", pin / "trace.csv"
    report = json.loads(validation.read_text())
    tc = json.loads((ROOT / "toolchain.json").read_text())
    assert report["status"] == "complete" and report["trace_sha256"] == roof.digest(trace)
    assert report["hashes"]["movie"] == roof.digest(movie) == run["candidate_sha256"][f"{WITNESS}.fm2"]
    assert report["hashes"]["emulator"] == tc["fceux"]["binary_sha256"]
    assert report["hashes"]["rom"] == tc["baseline"]["rom_file_sha256"]
    observed = {int(row["frame"]): row for row in rows(trace)}
    native = {int(row["frame"]): row for row in rows(scout / "trace.csv") if row["episode_id"] == WITNESS}
    assert list(observed) == list(native) == list(range(BRANCH, END + 1))
    assert all(row["ram_hex"] == observed[frame]["ram_hex"] for frame, row in native.items())
    return dict(movie_sha256=roof.digest(movie), trace_sha256=roof.digest(trace),
                validation_sha256=roof.digest(validation), matching_full_ram_frames=len(native),
                checkpoints=[point(observed[frame]) for frame in (7584, 7590, 7596, 7628, 7640, 7656)])


def collect():
    summary = OUT / "model.json"
    model = json.loads(summary.read_text())
    scout = OUT / "scout-001"
    manifest = scout / "run.json"
    run = json.loads(manifest.read_text())
    assert run["status"] == "complete" and run["counters"]["control_replays"] == 1
    milestones, trace = scout / "milestones.csv", scout / "trace.csv"
    assert all(roof.digest(path) == run["outputs_sha256"][path.name] for path in (milestones, trace))
    changes = {(row["episode_id"], row["milestone_id"]): point(row) for row in rows(milestones)
               if row["episode_id"] != "baseline"}
    counts = Counter(label for _, label in changes)
    activations = [pose for (_, label), pose in changes.items() if label == "activation"]
    assert all((pose["frame"], pose["camera"], pose["warp_control"]) == (7596, 770, 6) for pose in activations)

    labels = {"clearance": "west-clearance", "support": "pipe-support"}
    matched = 0
    for group in model["groups"]:
        for lead in group["leaders"]:
            episode = f"j{lead['launch']}-a{lead['hold']}-p{lead['prepare']}-l{lead['brake']}"
            sample = changes[episode, labels[group["label"]]]
            assert tuple(sample[key] for key in ("frame", "x_ticks", "raw_speed", "force")) == tuple(lead["pose"])
            matched += 1
    support = next(group for group in model["groups"] if group["label"] == "support")
    best = support["leaders"][0]["bound_ticks"]
    return dict(model_sha256=roof.digest(summary), parent_trace_sha256=model["trace_sha256"],
                arithmetic_histories=model["histories"], arithmetic_pose_counts={g["label"]: g["distinct"] for g in model["groups"]},
                changed_histories=run["distinct_movie_count"] - 1, emulated_updates=run["counters"]["emulated_frames"],
                native_manifest_sha256=roof.digest(manifest), native_trace_sha256=roof.digest(trace),
                native_event_counts=dict(counts), modeled_landmark_matches=matched,
                earliest_clearance=min((pose for (_, label), pose in changes.items() if label == "west-clearance"),
                                       key=lambda pose: (pose["frame"], pose["x_ticks"])),
                best_support=changes[WITNESS, "pipe-support"], projected_x_at_7710=best / 16,
                projected_miss=(best - roof.MOUTH) / 16, pinned_replay=replay(run, scout))


if __name__ == "__main__":
    print(json.dumps(collect(), indent=2))
