#!/usr/bin/env python3
"""Verify the shelf descent, continued contacts, and selected stock NES replays."""

from collections import Counter
import json
import sys

import edge
import pipe_contact
import pipe_depth
import pipe_exit
import recover
import scout
import upper_contact
from scout import HERE, OUT, ROOT, digest


sys.path.insert(0, str(ROOT / "experiments/E128-four-two-clip-steering"))
from catalog_clip import point, rows  # noqa: E402


UPPER_SHA = "fa025e7518acd7217528d5b89d848c92e4a011c96124c54e623fd37b6cd3913d"
STRIP_SHA = "4fc058e31f82ce3b837749b0f89fe52dc16796234e99001ffe6d894786368e0f"
CORRECTION_SHA = "35955019844fa1b2ccfd3a170faf5b5a70bcd3f3b3493ee930849079919b03c5"


def read(path):
    return json.loads(path.read_text())


def batch(relative, parent, config, rom):
    folder = OUT / f"{relative}-001"
    local_config = OUT / f"{relative}.json"
    manifest = folder / "run.json"
    run = read(manifest)
    assert run["status"] == "complete" and read(local_config) == config == run["config"]
    assert run["hashes_sha256"]["config"] == digest(local_config)
    assert run["hashes_sha256"]["movie"] == parent and run["hashes_sha256"]["rom"] == rom
    count = len(config["trials"])
    span = config["end_frame"] - config["branch_frame"]
    assert run["counters"] == dict(episodes=count + 1, control_replays=1,
                                   emulated_frames=config["branch_frame"] + (count + 2) * span,
                                   comparison_frames=span)
    assert run["counters"]["emulated_frames"] <= config["limits"]["max_emulated_frames"]
    assert run["distinct_movie_count"] == count + 1
    outputs = {name: digest(folder / name) for name in ("complete.txt", "episodes.csv", "milestones.csv", "trace.csv")}
    assert all(run["outputs_sha256"][name] == sha for name, sha in outputs.items())
    counted = Counter(f'{row["milestone_id"]}/{row["frame"]}' for row in rows(folder / "milestones.csv")
                      if row["episode_id"] != "baseline")
    return dict(manifest_sha256=digest(manifest), config_sha256=digest(local_config),
                outputs_sha256=outputs, counters=run["counters"], changed_trials=count,
                milestones=dict(sorted(counted.items())))


def replay(relative, trial, name, frames, runtime):
    native = OUT / f"{relative}-001"
    observer = OUT / f"fceux-{name}-001"
    report = read(observer / "validation.json")
    trace = observer / "trace.csv"
    hashes = report["hashes"]
    assert report["status"] == "complete" and report["trace_sha256"] == digest(trace)
    assert hashes["movie"] == digest(HERE / f"candidates/{name}.fm2")
    assert hashes["movie"] == read(native / "run.json")["candidate_sha256"][trial + ".fm2"]
    assert hashes["rom"] == runtime["baseline"]["rom_file_sha256"]
    assert hashes["emulator"] == runtime["fceux"]["binary_sha256"]
    measured = {int(row["frame"]): bytes.fromhex(row["ram_hex"]) for row in rows(trace)}
    samples = {int(row["frame"]): bytes.fromhex(row["ram_hex"]) for row in rows(native / "trace.csv")
               if row["episode_id"] == trial and int(row["frame"]) in measured}
    assert samples and all(measured[frame] == ram and len(ram) == 2048 for frame, ram in samples.items())
    checkpoints = [dict(point(frame, measured[frame]), engine=measured[frame][0x0E],
                        vertical_speed=(measured[frame][0x9F] + 128) % 256 - 128) for frame in frames]
    return dict(hashes=hashes, trace_sha256=report["trace_sha256"], matching_ram_frames=len(samples),
                checkpoints=checkpoints)


def recovery_frontier():
    endpoints, timer = [], []
    for group in (0, 1):
        folder = OUT / f"recovery-{group}-001"
        for row in rows(folder / "trace.csv"):
            if row["episode_id"] == "baseline":
                continue
            ram = bytes.fromhex(row["ram_hex"])
            if ram[0x0E] != 8 or (ram[0x785] != 1 and int(row["frame"]) != recover.END):
                continue
            sample = dict(trial=row["episode_id"], group=group, **point(int(row["frame"]), ram))
            if ram[0x785] == 1:
                timer.append(sample)
            if sample["frame"] == recover.END:
                endpoints.append(sample)
    best = max(endpoints, key=lambda row: (row["integer_separation"], row["x"]))
    assert (best["x"], best["integer_separation"], best["raw_speed"]) == (916.8125, 131, 40)
    near = max(timer, key=lambda row: (row["integer_separation"], row["x"] - row["camera"]))
    assert (near["frame"], near["x"], near["camera"]) == (6963, 876.75, 745)
    return dict(best_endpoint=best, best_last_hold=near, live_endpoints=len(endpoints))


def pipe_frontier():
    candidates = []
    failures = {}
    for kind in pipe_exit.KINDS:
        folder = OUT / f"pipe-exit-{kind}-001"
        counts = Counter()
        for row in rows(folder / "episodes.csv"):
            trial = row["episode_id"]
            if trial == "baseline":
                continue
            if row["first_failure_frame"]:
                counts[row["first_failure_frame"]] += 1
            ram = bytes.fromhex(row["terminal_ram_hex"])
            if ram[0x0E] == 8 and (ram[0x750], ram[0x751], ram[0xB5]) == (47, 0, 1):
                candidates.append(dict(kind=kind, trial=trial, **point(pipe_exit.END, ram)))
        failures[kind] = dict(sorted(counts.items()))
    fastest = max(candidates, key=lambda row: (row["x"], row["raw_speed"]))
    separated = max(candidates, key=lambda row: (row["integer_separation"], row["x"]))
    assert len(candidates) == 20 and len(failures["above"]) == 5
    assert (fastest["x"], fastest["integer_separation"]) == (1215.6875, 125)
    assert (separated["x"], separated["integer_separation"]) == (1212.6875, 127)
    return dict(failure_updates=failures, live_exits=len(candidates), fastest=fastest,
                largest_separation=separated, optimistic_required_x=1231.625)


def upper_frontier():
    folder = OUT / "later-upper-001"
    terminal, last_hold = [], []
    for row in rows(folder / "trace.csv"):
        if row["episode_id"] == "baseline":
            continue
        frame = int(row["frame"])
        ram = bytes.fromhex(row["ram_hex"])
        if frame == upper_contact.END:
            terminal.append(dict(trial=row["episode_id"], **point(frame, ram)))
        if 6933 <= frame <= 6940 and ram[0x785] == 1:
            last_hold.append(dict(trial=row["episode_id"], **point(frame, ram)))
    best = max(terminal, key=lambda row: (row["integer_separation"], row["x"]))
    nearest = max(last_hold, key=lambda row: row["x"] - row["camera"])
    assert (best["x"], best["integer_separation"], best["raw_speed"]) == (915.6875, 131, 40)
    assert (nearest["frame"], nearest["x"], nearest["camera"]) == (6938, 812.625, 681)
    return dict(best_endpoint=best, best_last_hold=nearest, terminal_observations=len(terminal))


def main():
    runtime = read(ROOT / "toolchain.json")
    rom = runtime["baseline"]["rom_file_sha256"]
    jobs = [("descent", scout.MOVIE_SHA, scout.config()),
            ("early-descent", scout.EARLY_SHA, scout.config(scout.EARLY_BRANCH)),
            ("agent-goomba/first-jump", UPPER_SHA, read(OUT / "agent-goomba/first-jump.json")),
            ("agent-top/jump", STRIP_SHA, read(OUT / "agent-top/jump.json")),
            ("agent-x800/x800-correction", scout.EARLY_SHA, read(OUT / "agent-x800/x800-correction.json")),
            ("agent-x800/strip-transfer", CORRECTION_SHA, read(OUT / "agent-x800/strip-transfer.json")),
            ("later-upper", scout.EARLY_SHA, upper_contact.config())]
    jobs.extend((f"edge-{launch}", edge.MOVIE_SHA, edge.config(launch)) for launch in edge.LAUNCHES)
    jobs.extend((f"recovery-{group}", recover.MOVIE_SHA, recover.config(group)) for group in (0, 1))
    jobs.extend((("pipe-contact", pipe_contact.MOVIE_SHA, pipe_contact.config()),
                 ("pipe-depth", pipe_depth.MOVIE_SHA, pipe_depth.config())))
    jobs.extend((f"pipe-exit-{kind}", pipe_exit.MOVIE_SHA, pipe_exit.config(kind)) for kind in pipe_exit.KINDS)
    batches = {name: batch(name, parent, config, rom) for name, parent, config in jobs}
    selected = (("agent-goomba/first-jump", "j6850-h1", "early-shelf-ground", (6850, 6869, 6885)),
                ("early-descent", "j6886-h5-none", "fast-descent", (6903, 6912, 6921, 6923)),
                ("recovery-0", "prefix0-pulse6947-restart6949-g6960h4", "earlier-thin-strip", (6940, 6948, 6963, 6982)),
                ("agent-top/jump", "j6960-h04", "fast-far-floor", (6939, 6960, 7001, 7040, 7044)),
                ("pipe-depth", "p1-l0h3-c7050-t7057", "near-pipe-interior", (7053, 7056, 7062, 7068)),
                ("pipe-exit-running", "r7063-s0-d0-h0", "fast-pipe-run", (7062, 7089, 7103, 7110)),
                ("agent-x800/strip-transfer", "j6944-h1", "upper-strip-transfer", (6914, 6922, 6933, 6937, 6964, 6982)),
                ("later-upper", "d0-f0-r6923-g4-j6944", "later-upper-transfer", (6912, 6915, 6923, 6934, 6938, 6982)))
    replays = {name: replay(relative, trial, name, frames, runtime) for relative, trial, name, frames in selected}
    assert (replays["fast-descent"]["checkpoints"][2]["x"], replays["fast-far-floor"]["checkpoints"][-1]["x"]) == (
        810.5625, 1118.0625)
    assert (replays["near-pipe-interior"]["checkpoints"][2]["x"],
            replays["fast-pipe-run"]["checkpoints"][-1]["x"]) == (1151.375, 1215.6875)
    upper = replays["upper-strip-transfer"]["checkpoints"]
    assert [(upper[i]["frame"], upper[i]["x"], upper[i]["integer_separation"]) for i in (3, 5)] == [
        (6937, 811.875, 130), (6982, 916.9375, 130)]
    assert replays["later-upper-transfer"]["checkpoints"][-1]["x"] == 915.6875
    return dict(batches=batches, replays=replays, low_recovery=recovery_frontier(), pipe_exit=pipe_frontier(),
                later_upper=upper_frontier())


if __name__ == "__main__":
    print(json.dumps(main(), indent=2))
