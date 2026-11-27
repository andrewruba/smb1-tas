#!/usr/bin/env python3
"""Summarize the staircase batch and verify its selected FCEUX replay."""

from collections import Counter
import csv
from hashlib import file_digest
import json
from pathlib import Path

from scout import BRANCH, END, OUT, ROOM


TRIAL = "a1-left-l3-turn7556-h1"
MOVIE = "shallow-stair-contact.fm2"
CHECKPOINTS = (7539, 7540, 7542, 7552, 7555, 7556, 7557, 7558, 7559, 7560, 7563)


def rows(path):
    with path.open(newline="") as stream:
        yield from csv.DictReader(stream)


def digest(path):
    with path.open("rb") as stream:
        return file_digest(stream, "sha256").hexdigest()


def point(trial, frame, ram):
    x = ram[0x6D] * 256 + ram[0x86] + ram[0x400] / 256
    raw_x = ram[0x57] - 256 if ram[0x57] >= 128 else ram[0x57]
    return dict(trial=trial, frame=frame, x=x, y=ram[0xCE], raw_x=raw_x,
                state=ram[0x1D], moving=ram[0x45], collision=ram[0x490],
                side_timer=ram[0x785])


def main():
    native = OUT / "scout-001"
    fceux = OUT / "fceux-contact-001"
    run = json.loads((native / "run.json").read_text())
    replay = json.loads((fceux / "validation.json").read_text())
    assert run["status"] == replay["status"] == "complete"
    for name in ("milestones.csv", "trace.csv"):
        assert digest(native / name) == run["outputs_sha256"][name]
    assert digest(fceux / "trace.csv") == replay["trace_sha256"]
    kept = Path(__file__).resolve().parent / "candidates" / MOVIE
    assert digest(kept) == replay["hashes"]["movie"]
    assert replay["hashes"]["movie"] == run["candidate_sha256"][f"{TRIAL}.fm2"]

    events = Counter(row["milestone_id"] for row in rows(native / "milestones.csv")
                     if row["episode_id"] != "baseline")
    retained = {}
    shallow, supports = [], []
    for row in rows(native / "trace.csv"):
        trial, frame = row["episode_id"], int(row["frame"])
        if trial == "baseline":
            continue
        ram = bytes.fromhex(row["ram_hex"])
        if trial == TRIAL:
            retained[frame] = ram
        if not all(ram[int(address, 16)] == value for address, value in ROOM.items()):
            continue
        state = point(trial, frame, ram)
        if 37 <= state["y"] <= 47:
            shallow.append(state)
        if state["y"] == 48 and state["state"] == 0 and 752 <= state["x"] < 768:
            supports.append(state)

    independent = {int(row["frame"]): bytes.fromhex(row["ram_hex"])
                   for row in rows(fceux / "trace.csv")}
    assert list(independent) == list(range(BRANCH, END + 1))
    assert list(retained) == list(range(BRANCH + 1, END + 1))
    assert all(len(independent[frame]) == 2048 and ram == independent[frame]
               for frame, ram in retained.items())
    contacts = {int(row["frame"]): int(row["s0"]) for row in rows(fceux / "hooks.csv")
                if row["site"] == "impede"}
    assert [contacts[frame] for frame in range(7555, 7561)] == [1, 2, 2, 2, 2, 1]
    inside = min((p for p in shallow if p["x"] >= 766), key=lambda p: p["frame"], default=None)
    peak = max(state["x"] for state in shallow)
    support = max(state["x"] for state in supports)
    assert (events["inside"], inside, peak, support) == (0, None, 760.25, 759.25)
    return dict(
        source=run["source"], changed_trials=run["counters"]["episodes"] - 1,
        counters=run["counters"], native_trace_sha256=run["outputs_sha256"]["trace.csv"],
        milestones={name: events[name] for name in
                    ("shallow_apex", "inward_contact", "step_support", "inside")},
        furthest_shallow_x=peak, furthest_ground_x=support, inner_probe_x=766,
        replay=dict(hashes=replay["hashes"], trace_sha256=replay["trace_sha256"],
                    hooks_sha256=digest(fceux / "hooks.csv"),
                    matching_internal_ram_frames=len(retained),
                    corrections=[dict(frame=frame, direction=contacts[frame])
                                 for frame in range(7555, 7561)],
                    checkpoints=[point(TRIAL, frame, independent[frame])
                                 for frame in CHECKPOINTS]),
    )


if __name__ == "__main__":
    print(json.dumps(main(), indent=2))
