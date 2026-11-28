#!/usr/bin/env python3
"""Verify the upper-row controller replays and their lower-strip timing."""

from collections import Counter
import json
from pathlib import Path

from release import END, OUT, ROOT, digest, rows


HERE = Path(__file__).resolve().parent
MOVIES = {"hold": ("matched-camera-hold.fm2", "carry-01-001"),
          "restart": ("earlier-airborne-restart.fm2", "carry-05-001")}
EPISODE = "bridge-6944"


def point(frame, ram):
    x = ram[0x6D] * 256 + ram[0x86]
    camera = ram[0x71A] * 256 + ram[0x71C]
    return dict(frame=frame, x=x + ram[0x400] / 256, y=ram[0xCE], camera=camera, separation=x - camera,
                raw_speed=ram[0x57], force=ram[0x705], side_timer=ram[0x785])


def measured(folder):
    path = folder / "run.json"
    manifest = json.loads(path.read_text())
    assert manifest["status"] == "complete" and manifest["counters"]["control_replays"] == 1
    milestones = folder / "milestones.csv"
    assert digest(milestones) == manifest["outputs_sha256"][milestones.name]
    events = [row for row in rows(milestones) if row["episode_id"] != "baseline"]
    summary = dict(run=folder.name, source=manifest["source"], manifest_sha256=digest(path),
                   trace_sha256=manifest["outputs_sha256"]["trace.csv"],
                   counters=manifest["counters"], milestones=dict(Counter(row["milestone_id"] for row in events)))
    return manifest, events, summary


def native_trace(folder, manifest, episode):
    path = folder / "trace.csv"
    assert digest(path) == manifest["outputs_sha256"][path.name]
    return {int(row["frame"]): bytes.fromhex(row["ram_hex"]) for row in rows(path) if row["episode_id"] == episode}


def replay(name, scout_runs, carry_runs, toolchain):
    filename, batch = MOVIES[name]
    movie = HERE / "candidates" / filename
    branch = carry_runs[batch]
    source = Path(branch["movie"])
    scout = source.parents[1]
    folder = OUT / f"fceux-{name}-001"
    validation, trace = folder / "validation.json", folder / "trace.csv"
    report = json.loads(validation.read_text())
    assert report["status"] == "complete" and digest(trace) == report["trace_sha256"]
    assert report["hashes"]["movie"] == digest(movie) == branch["candidate_sha256"][f"{EPISODE}.fm2"]
    assert report["hashes"]["emulator"] == toolchain["fceux"]["binary_sha256"]
    assert report["hashes"]["rom"] == toolchain["baseline"]["rom_file_sha256"]
    air = native_trace(scout, scout_runs[scout.name], source.stem)
    grounded = native_trace(OUT / batch, branch, EPISODE)
    branch_frame = branch["config"]["branch_frame"]
    assert air[branch_frame] == grounded[branch_frame]
    expected = {frame: ram for frame, ram in air.items() if frame < branch_frame} | grounded
    actual = {int(row["frame"]): bytes.fromhex(row["ram_hex"]) for row in rows(trace)}
    assert list(actual) == list(range(6920, END + 1))
    assert all(ram == actual[frame] for frame, ram in expected.items()) and len(expected) == 62
    return dict(movie=f"candidates/{filename}", sha256=digest(movie), batch=batch, episode=EPISODE,
                validation_sha256=digest(validation), trace_sha256=digest(trace), matching_full_ram_frames=len(expected),
                checkpoints=[point(frame, actual[frame]) for frame in (6921, 6922, 6923, 6933, 6936, 6937, END)])


def collect():
    scouts, scouting = {}, []
    for folder in sorted(OUT.glob("scout-*-001")):
        run, _, info = measured(folder)
        assert info["milestones"] == {"east-side": 512, "held-ground": 512, "live-end": 512}
        scouts[folder.name] = run
        scouting.append(info)
    path = OUT / "ground-model.json"
    model = json.loads(path.read_text())
    carries, continuing, ends = {}, [], []
    for index, lead in enumerate(model.pop("leaders"), start=1):
        folder = OUT / f"carry-{index:02d}-001"
        run, observed, info = measured(folder)
        assert info["milestones"] == {"last-hold": 3, "live-end": 3}
        carries[folder.name] = run
        for row in observed:
            state = point(int(row["frame"]), bytes.fromhex(row["ram_hex"]))
            if row["milestone_id"] == "last-hold":
                assert (state["frame"], state["x"] * 16, state["camera"], state["raw_speed"], state["side_timer"]) == (
                    lead["frame"], lead["x_ticks"], lead["camera"], lead["raw_speed"], 1)
            elif row["milestone_id"] == "live-end":
                ends.append(state)
        continuing.append(info)
    assert len(scouts) == 4 and len(ends) == 24
    toolchain = json.loads((ROOT / "toolchain.json").read_text())
    return dict(scouts=scouting, model_sha256=digest(path), model=model, continuations=continuing,
                matched_predicted_holds=len(ends), position_qualified=sum(state["x"] >= 911.625 for state in ends),
                jointly_qualified=sum(state["x"] >= 911.625 and state["separation"] >= 132 for state in ends),
                best_x=max(ends, key=lambda state: state["x"]),
                replays={name: replay(name, scouts, carries, toolchain) for name in MOVIES})


if __name__ == "__main__":
    print(json.dumps(collect(), indent=2))
