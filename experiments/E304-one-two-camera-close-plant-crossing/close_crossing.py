#!/usr/bin/env python3
"""Replay the width-128 NES 1-2 roof approach and its bounded turns."""

import argparse
import csv
from itertools import product
import json
from pathlib import Path
import shutil
import subprocess
import sys


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = ROOT / "local/experiments/E304"
ARCHIVE = ROOT / "local/experiments/E191/approach-001"
EPISODE = "sep128-p1-r2"
PARENT = ARCHIVE / "candidates" / f"{EPISODE}.fm2"
PARENT_SHA = "6e56ebfcecdef18884e455043079ae205928edc9b99547ba35371b031e934d75"
sys.path[:0] = [str(ROOT / "experiments/E302-one-two-delayed-plant-crossing"),
                str(ROOT / "experiments/E191-one-two-close-camera")]
from crossing import (DEADLINE, LB, LR, MOUTH, RB, RBA, ROOM, SCOUT_END, SUPPORT,
                      TURN_END, clear, config, diagnostic, event, harness, load,
                      movie_masks, support, timing_job, trial, window)  # noqa: E402
from approach import movement, step  # noqa: E402


BRANCH = 3598
CAMERA_EDITS = {"two-pulses": (3599, 3609), "three-pulses": (3599, 3601, 3609)}
SCOUT_SAMPLES = (3599, 3600, 3601, 3609, 3661, 3662, 3663, 3664, 3698, 3699, 3700, 3701, 3702)
POSE_FIELDS = "frame x y speed cache force state engine camera separation warp_control".split()


def reference():
    receipt = load(ARCHIVE / "run.json")
    trace = ARCHIVE / "trace.csv"
    trace_sha = clear.digest(trace)
    assert receipt["status"] == "complete" and receipt["outputs_sha256"][trace.name] == trace_sha
    assert receipt["candidate_sha256"][PARENT.name] == clear.digest(PARENT) == PARENT_SHA
    frames = {f: b for name, f, b in clear.rows(trace) if name == EPISODE}
    p = diagnostic(3661, frames[3661])
    assert (p["x"], p["y"], p["speed"], p["cache"], p["force"], p["camera"], p["state"]) == (
        2824.8125, 64, 40, 40, 204, 2696, 0)

    pads = movie_masks(PARENT)
    projections = {}
    for label, changes in {"archived": (), **CAMERA_EDITS}.items():
        s = movement(frames[3585])
        camera = 2563
        for f in range(3586, 3662):
            old_x = s["x256"] // 256
            s = step(s, LR if f in changes else pads[f-1])
            assert s["speed"] > 0
            if f >= 3600:
                camera += s["x256"] // 256 - old_x
            if label == "archived" and f in frames:
                assert s == movement(frames[f]), f
                assert camera == diagnostic(f, frames[f])["camera"], f
        projections[label] = (s["x256"] / 256, s["speed"], s["force"], camera)
    assert projections == {"archived": (2824.8125, 40, 204, 2696),
                           "two-pulses": (2825.625, 40, 100, 2697),
                           "three-pulses": (2825.5625, 40, 100, 2697)}
    return frames, trace_sha, projections


def scout_job():
    trials = []
    for launch, hold in product(range(3662, 3665), range(1, 4)):
        pads = dict.fromkeys(range(3662, SCOUT_END+1), RB)
        if launch == 3664:
            pads[3662] = LR
        pads.update(dict.fromkeys(range(launch, launch+hold), RBA))
        trials.append(trial(f"archived-j{launch}-h{hold}", BRANCH, SCOUT_END, pads, PARENT))
    for label, changes in CAMERA_EDITS.items():
        pads = dict.fromkeys(range(3662, SCOUT_END+1), RB)
        pads[3662] = pads[3663] = RBA
        pads.update(dict.fromkeys(changes, LR))
        trials.append(trial(f"{label}-j3662-h2", BRANCH, SCOUT_END, pads, PARENT))
    return config(BRANCH, SCOUT_END, trials, [event("middle-support", 3693, SCOUT_END, SUPPORT)],
                  [window(BRANCH, SCOUT_END)])


def turn_job(movie):
    schedules = [(first, clamp, None) for first, clamp in product(range(3703, 3709), (False, True))]
    schedules += [(first, True, again) for first, again in product((3704, 3706), (3713, 3715))]
    trials = []
    for first, clamp, again in schedules:
        label = f"turn-{first}-{'clamp' if clamp else 'left'}"
        pads = {f: RB if f < first else LB for f in range(SCOUT_END+1, TURN_END+1)}
        if clamp:
            pads[first] = LR
        if again is not None:
            pads[again] = LR
            label += f"-again{again}"
        trials.append(trial(label, SCOUT_END, TURN_END, pads, movie))
    return config(SCOUT_END, TURN_END, trials,
                  [event("warp-four", SCOUT_END+1, TURN_END, {**ROOM, "0x06d6": 4})],
                  [window(SCOUT_END, TURN_END)])


def batch(tag, movie, job, run):
    folder = OUT / tag
    if run:
        OUT.mkdir(parents=True, exist_ok=True)
        path = OUT / f"{tag}.json"
        with path.open("x") as stream:
            stream.write(json.dumps(job, indent=2) + "\n")
        subprocess.run([sys.executable, "-B", str(clear.HARNESS), "--movie", str(movie),
                        "--config", str(path), "--out", str(folder), "--timeout", "180"],
                       cwd=ROOT, check=True)
    receipt = load(folder / "run.json")
    trace = folder / "trace.csv"
    assert receipt["status"] == "complete" and receipt["config"] == job
    assert receipt["hashes_sha256"]["movie"] == clear.digest(movie)
    assert receipt["outputs_sha256"][trace.name] == clear.digest(trace)
    assert receipt["counters"]["control_replays"] == 1
    all_frames = {}
    for label, f, b in clear.rows(trace):
        all_frames.setdefault(label, {})[f] = b
    assert list(all_frames) == ["baseline", *(t["id"] for t in job["trials"])]
    candidates = {}
    for name, frames in all_frames.items():
        assert list(frames) == list(range(job["branch_frame"], job["end_frame"]+1))
        if name != "baseline":
            path = folder / "candidates" / f"{name}.fm2"
            assert clear.digest(path) == receipt["candidate_sha256"][path.name]
            candidates[name] = (path, frames)
    return all_frames["baseline"], candidates, receipt


def scout(saved, run):
    control, branches, receipt = batch("scout", PARENT, scout_job(), run)
    common = set(control) & set(saved)
    assert common and all(control[f] == saved[f] for f in common)
    observations, ranked, survivors = {}, [], []
    for name, (movie, frames) in branches.items():
        assert frames[BRANCH] == saved[BRANCH]
        poses = {f: diagnostic(f, b) for f, b in frames.items()}
        p = poses[SCOUT_END]
        sample = poses[3700]
        observations[name] = dict(
            first_middle_support=next((f for f, pose in poses.items() if support(pose)), None),
            first_injury=next((f for f, pose in poses.items() if pose["engine"] == 11), None),
            samples={f: poses[f] for f in SCOUT_SAMPLES if f >= 3661 or name.startswith(("two-", "three-"))})
        if support(p):
            survivors.append((p["separation"], -p["camera"], -sample["speed"], name, movie, frames))
            if min(p["speed"], p["cache"]) >= 36 and p["camera"] >= 2799 and p["separation"] <= 128:
                ranked.append((-p["camera"], p["separation"], p["x"], name, movie, frames))
    selected, seen = {}, set()
    for _, _, _, name, movie, frames in sorted(ranked):
        if frames[SCOUT_END] not in seen and len(selected) < 2:
            selected[name] = movie, frames
            seen.add(frames[SCOUT_END])
    return selected, min(survivors, default=None), dict(
        archive_matches=len(common), counters=receipt["counters"], selected=list(selected), episodes=observations)


def compact(pose):
    return {key: pose[key] for key in POSE_FIELDS} if pose is not None else None


def compact_scout(report):
    for episode in report["episodes"].values():
        episode["samples"] = {f: compact(pose) for f, pose in episode["samples"].items()
                              if f in (3661, 3662, 3663, 3664, 3700, 3702)}
    return report


def turns(selected, run):
    qualifying, mapped, observations = [], [], {}
    for start, (movie, scout_frames) in selected.items():
        tag = f"turn-{start}"
        control, branches, receipt = batch(tag, movie, turn_job(movie), run)
        assert control[SCOUT_END] == scout_frames[SCOUT_END]
        episodes = {}
        for name, (path, frames) in branches.items():
            assert frames[SCOUT_END] == scout_frames[SCOUT_END]
            poses = {f: diagnostic(f, b) for f, b in frames.items()}
            p = poses[TURN_END]
            gate = next((s for s in poses.values() if s["engine"] == 8 and s["warp_control"] == 4), None)
            west = next((s for s in poses.values() if s["engine"] == 8 and s["warp_control"] == 4
                         and s["speed"] < 0), None)
            bound = None
            if gate and p["engine"] == 8 and p["warp_control"] == 4:
                west_speed = max(0, -p["speed"])
                travel = sum(max(16, min(40, west_speed+2*i)) for i in range(1, DEADLINE-TURN_END+1)) / 16
                bound = p["x"] - travel
                observation = (bound, start, name, path, {**scout_frames, **frames})
                mapped.append(observation)
                if bound <= MOUTH:
                    qualifying.append(observation)
            episodes[name] = dict(mapping=compact(gate), west=compact(west), final=compact(p),
                                  optimistic_x3758=bound)
        observations[start] = dict(counters=receipt["counters"], episodes=episodes)
    return sorted(qualifying)[:2], min(mapped, default=None), observations


def timings(qualifying, run):
    observations, leaders = {}, []
    for _, start, turn, movie, expected in qualifying:
        tag = f"timing-{start}-{turn}"
        control, branches, receipt = batch(tag, movie, timing_job(movie), run)
        assert control[TURN_END] == expected[TURN_END]
        marks = OUT / tag / "milestones.csv"
        assert clear.digest(marks) == receipt["outputs_sha256"][marks.name]
        episodes = {}
        with marks.open(newline="") as stream:
            for row in csv.DictReader(stream):
                episodes.setdefault(row["episode_id"], {})[row["milestone_id"]] = int(row["frame"])
        for name, (path, frames) in branches.items():
            assert frames[TURN_END] == expected[TURN_END]
            result = episodes.setdefault(name, {})
            result["deadline"] = compact(diagnostic(DEADLINE, frames[DEADLINE]))
            if "world-four-playable" in result:
                leaders.append((result["world-four-playable"], f"{tag}-{name}", path, {**expected, **frames}))
        observations[tag] = dict(counters=receipt["counters"], episodes=episodes)
    return min(leaders, default=None), observations


def pinned(label, source, frames, run):
    last = max(frames)
    folder = OUT / f"pinned-{label}"
    movie = HERE / "candidates" / f"{label}.fm2"
    if run and not (folder / "validation.json").exists():
        movie.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source, movie)
        subprocess.run([sys.executable, "-B", str(ROOT / "experiments/E105-eight-four-nearer-fish/verify.py"),
                        "--movie", str(movie), "--out", str(folder), "--start", str(BRANCH), "--end", str(last)],
                       cwd=ROOT, check=True)
    receipt = load(folder / "validation.json")
    pins = load(ROOT / "toolchain.json")
    trace = folder / "trace.csv"
    assert receipt["status"] == "complete"
    assert receipt["hashes"]["emulator"] == pins["fceux"]["binary_sha256"]
    assert receipt["hashes"]["rom"] == pins["baseline"]["rom_file_sha256"]
    assert receipt["hashes"]["movie"] == clear.digest(movie) == clear.digest(source)
    assert receipt["trace_sha256"] == clear.digest(trace)
    samples = {f: b for _, f, b in clear.rows(trace)}
    assert list(samples) == list(range(BRANCH, last+1)) and samples == frames
    watch = (*SCOUT_SAMPLES, 3707, 3709, 3711, 3714, 3717, 3718, DEADLINE)
    return dict(movie=str(movie.relative_to(HERE)), movie_sha256=receipt["hashes"]["movie"],
                trace_sha256=receipt["trace_sha256"], matched_ram_frames=len(samples),
                key_samples={f: diagnostic(f, samples[f]) for f in watch if f in samples})


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("check", "scout", "turn", "timing", "verify", "report"))
    stage = parser.parse_args().stage
    reference_frames, reference_hash, projections = reference()
    if stage == "check":
        inputs = harness.h.read_movie(PARENT)[3]
        for job, expected in ((scout_job(), 4950), (turn_job(PARENT), 3990), (timing_job(PARENT), 4886)):
            harness.validate_config(job, inputs)
            assert job["limits"]["max_emulated_frames"] == expected
        print("Checked the archived approach, source movement, and all fixed input bounds without gameplay.")
        return
    selected, local, scout_report = scout(reference_frames, stage == "scout")
    if stage == "scout":
        print(json.dumps(scout_report, indent=2))
        return
    qualified, mapped, turn_report = turns(selected, stage == "turn")
    if stage == "turn":
        print(json.dumps(dict(turns=turn_report, qualified=[r[:3] for r in qualified]), indent=2))
        return
    timed, timing_report = timings(qualified, stage == "timing")
    if stage == "timing":
        print(json.dumps(timing_report, indent=2))
        return
    evidence = None
    if timed:
        _, name, movie, frames = timed
        evidence = dict(episode=name, **pinned("timed-return", movie, frames, stage == "verify"))
    elif mapped:
        bound, start, name, movie, frames = mapped
        evidence = dict(episode=f"{start}-{name}", optimistic_x3758=bound,
                        **pinned("camera-close-plant-crossing", movie, frames, stage == "verify"))
    elif local:
        _, _, _, name, movie, frames = local
        evidence = dict(episode=name, **pinned("camera-close-plant-crossing", movie, frames, stage == "verify"))
    print(json.dumps(dict(archive_movie_sha256=PARENT_SHA, archive_trace_sha256=reference_hash,
                          projections=projections, scout=compact_scout(scout_report), turns=turn_report,
                          timing=timing_report, pinned=evidence), indent=2))


if __name__ == "__main__":
    main()
