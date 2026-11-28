#!/usr/bin/env python3
"""Verify and compact the stock NES 8-2 gap-bounce observations."""

from collections import Counter
import json
from pathlib import Path

from bounce_math import LOCAL as NATIVE, digest, rows, signed, vertical


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
LOCAL = NATIVE.parent
PICKS = {
    "deep": ("a25-r12340n4-go12356", "deep-bounce", (12365, 12366)),
    "foot": ("a19-r12351n1-go12360", "first-lower-foot", (12357, 12378, 12379, 12380)),
}


def point(ram):
    y, vy, force, fraction = vertical(ram)
    return dict(x=ram[0x6D] * 256 + ram[0x86] + ram[0x400] / 256, y=y, raw_speed=signed(ram[0x57]),
                vertical_speed=vy, vertical_force=force, y_fraction=fraction, state=ram[0x1D],
                collision=ram[0x490], bill_state=ram[0x1E])


def collect():
    manifest = NATIVE / "run.json"
    report = json.loads(manifest.read_text())
    assert report["status"] == "complete" and report["counters"]["episodes"] == 841
    assert report["counters"]["control_replays"] == 1
    trace, events = NATIVE / "trace.csv", NATIVE / "milestones.csv"
    for path in (trace, events):
        assert digest(path) == report["outputs_sha256"][path.name]
    counts = Counter(r["milestone_id"] for r in rows(events))
    assert counts == {"gap-bill-bounce": 385}
    selected = {row[0]: {} for row in PICKS.values()}
    for row in rows(trace):
        if row["episode_id"] in selected:
            selected[row["episode_id"]][int(row["frame"])] = bytes.fromhex(row["ram_hex"])

    verified = {}
    toolchain = json.loads((ROOT / "toolchain.json").read_text())
    for label, (episode, name, checkpoints) in PICKS.items():
        replay_dir = LOCAL / f"fceux-{label}-001"
        validation = replay_dir / "validation.json"
        replay = json.loads(validation.read_text())
        movie = HERE / f"candidates/{name}.fm2"
        assert replay["status"] == "complete" and replay["hashes"]["movie"] == digest(movie)
        assert replay["hashes"]["rom"] == toolchain["baseline"]["rom_file_sha256"]
        assert replay["hashes"]["emulator"] == toolchain["fceux"]["binary_sha256"]
        assert replay["trace_sha256"] == digest(replay_dir / "trace.csv")
        states = {int(r["frame"]): bytes.fromhex(r["ram_hex"]) for r in rows(replay_dir / "trace.csv")}
        assert list(states) == list(range(12346, 12391)) and states == selected[episode]
        stomp = checkpoints[0]
        assert states[stomp - 1][0x1E] == 1 and states[stomp][0x1E] == 32 and states[stomp][0x9F] == 253
        verified[label] = dict(episode=episode, movie=str(movie.relative_to(HERE)), movie_sha256=digest(movie),
                               checkpoints={f: point(states[f]) for f in checkpoints},
                               matching_full_ram_samples=len(states),
                               validation_sha256=digest(validation), trace_sha256=replay["trace_sha256"])

    foot = verified["foot"]["checkpoints"]
    assert (foot[12379]["x"], foot[12379]["y"], foot[12379]["state"]) == (3283.4375, 192, 0)
    assert foot[12380]["state"] == 2
    bound_path = LOCAL / "bounce-bound.json"
    bound = json.loads(bound_path.read_text())
    assert bound["checked_saved_updates"] == 2310 and bound["shortfall"] == 1.5625
    return dict(native=dict(manifest_sha256=digest(manifest), source=report["source"],
                            counters=report["counters"], events=dict(counts)),
                pinned_replays=verified, bounce_bound_sha256=digest(bound_path), bounce_bound=bound)


if __name__ == "__main__":
    print(json.dumps(collect(), indent=2))
