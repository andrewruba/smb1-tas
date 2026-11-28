#!/usr/bin/env python3
"""Check the selected 4-2 input movies and summarize the camera cutoff."""

import csv
from hashlib import file_digest
import json
from pathlib import Path
import runpy


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = ROOT / "local/experiments/E178"
SOURCE = "recovery-02-west-6940-crest-0000-001"
WITNESSES = {"close": ("close-running-recovery.fm2", "b311-r8-g0"),
             "hold": ("best-camera-hold.fm2", "b311-r8-g1")}


def digest(path):
    with path.open("rb") as stream:
        return file_digest(stream, "sha256").hexdigest()


def rows(path):
    with path.open(newline="") as stream:
        yield from csv.DictReader(stream)


def point(frame, ram):
    integer_x = ram[0x6D] * 256 + ram[0x86]
    camera = ram[0x71A] * 256 + ram[0x71C]
    return dict(frame=frame, x=integer_x + ram[0x400] / 256, y=ram[0xCE], camera=camera,
                separation=integer_x - camera, speed=ram[0x57], contact_timer=ram[0x785],
                direction=ram[0x45], force=ram[0x705])


def offset(sample):
    return sample["x"] - sample["camera"]


def checked_run(folder):
    path = folder / "run.json"
    report = json.loads(path.read_text())
    assert report["status"] == "complete" and report["counters"]["control_replays"] == 1
    compact = dict(run=folder.name, source=report["source"], manifest_sha256=digest(path),
                   trace_sha256=report["outputs_sha256"]["trace.csv"],
                   milestones_sha256=report["outputs_sha256"]["milestones.csv"], counters=report["counters"])
    return report, compact


def native_trace(run, episode):
    folder = OUT / run
    manifest, _ = checked_run(folder)
    path = folder / "trace.csv"
    assert digest(path) == manifest["outputs_sha256"][path.name]
    return {int(row["frame"]): bytes.fromhex(row["ram_hex"]) for row in rows(path) if row["episode_id"] == episode}


def check_replay(label):
    toolchain = json.loads((ROOT / "toolchain.json").read_text())
    movie_name, episode = WITNESSES[label]
    movie = HERE / "candidates" / movie_name
    folder = OUT / f"fceux-{label}-001"
    validation = folder / "validation.json"
    observed = json.loads(validation.read_text())
    trace = folder / "trace.csv"
    manifest, _ = checked_run(OUT / SOURCE)
    assert observed["status"] == "complete" and digest(trace) == observed["trace_sha256"]
    assert observed["hashes"]["movie"] == digest(movie) == manifest["candidate_sha256"][f"{episode}.fm2"]
    assert observed["hashes"]["emulator"] == toolchain["fceux"]["binary_sha256"]
    assert observed["hashes"]["rom"] == toolchain["baseline"]["rom_file_sha256"]
    prefix, continuation = native_trace("scout-west-001", "crest-0000"), native_trace(SOURCE, episode)
    assert prefix[6940] == continuation[6940]
    expected = {frame: ram for frame, ram in prefix.items() if frame < 6940} | continuation
    actual = {int(row["frame"]): bytes.fromhex(row["ram_hex"]) for row in rows(trace)}
    assert list(actual) == list(range(6936, 6983)) and actual == expected
    return dict(movie=f"candidates/{movie_name}", movie_sha256=digest(movie), episode=episode,
                pinned_validation_sha256=digest(validation), pinned_trace_sha256=digest(trace),
                matching_ram_snapshots=len(actual),
                checkpoints=[point(frame, actual[frame]) for frame in (6940, 6941, 6948, 6963, 6964, 6982)])


def collect():
    definition = runpy.run_path(str(HERE / "scout.py"), run_name="e178_definition")
    scouting = []
    for root in definition["ROOTS"]:
        report, compact = checked_run(OUT / f"scout-{root.label}-001")
        assert report["counters"]["episodes"] == 256
        contacts = definition["saved_contacts"](root)
        scouting.append(dict(**compact, changed_contact_states=len(contacts),
                             westward_directions=sum(row[4] for row in contacts.values())))

    recoveries, held, settled = [], [], []
    for folder in sorted(OUT.glob("recovery-*-001")):
        report, compact = checked_run(folder)
        assert report["counters"]["episodes"] == 385
        recoveries.append(compact)
        path = folder / "milestones.csv"
        assert digest(path) == report["outputs_sha256"][path.name]
        for row in rows(path):
            if row["episode_id"] == "baseline":
                continue
            frame, ram = int(row["frame"]), bytes.fromhex(row["ram_hex"])
            if row["milestone_id"] == "last-hold":
                held.append(point(frame, ram))
            elif row["milestone_id"] == "live-end":
                settled.append(point(frame, ram))

    assert len(recoveries) == 5 and len(held) == len(settled) == 1920
    assert sum(row["changed_contact_states"] for row in scouting) == 333
    qualifying_position = [sample for sample in settled if sample["x"] >= 911.625]
    joint = [sample for sample in qualifying_position if sample["separation"] >= 132]
    return dict(scouting=scouting, recoveries=recoveries, position_gate=911.625, separation_gate=132,
                confirmed_floor_recoveries=len(settled), position_qualified=len(qualifying_position),
                jointly_qualified=len(joint), best_held_offset=max(held, key=offset),
                best_live_offset=max(qualifying_position, key=offset),
                greatest_live_x=max(settled, key=lambda sample: sample["x"]),
                replays={label: check_replay(label) for label in WITNESSES})


if __name__ == "__main__":
    print(json.dumps(collect(), indent=2))
