#!/usr/bin/env python3
"""Verify the shelf descent, continued contacts, and selected stock NES replays."""

from collections import Counter
import json
import sys

import edge
import recover
import scout
from scout import HERE, OUT, ROOT, digest


sys.path.insert(0, str(ROOT / "experiments/E128-four-two-clip-steering"))
from catalog_clip import point, rows  # noqa: E402


UPPER_SHA = "fa025e7518acd7217528d5b89d848c92e4a011c96124c54e623fd37b6cd3913d"
STRIP_SHA = "4fc058e31f82ce3b837749b0f89fe52dc16796234e99001ffe6d894786368e0f"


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
    assert run["counters"] == dict(episodes=count + 1, control_replays=1,
                                   emulated_frames=config["limits"]["max_emulated_frames"],
                                   comparison_frames=config["end_frame"] - config["branch_frame"])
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


def main():
    runtime = read(ROOT / "toolchain.json")
    rom = runtime["baseline"]["rom_file_sha256"]
    jobs = [("descent", scout.MOVIE_SHA, scout.config()),
            ("early-descent", scout.EARLY_SHA, scout.config(scout.EARLY_BRANCH)),
            ("agent-goomba/first-jump", UPPER_SHA, read(OUT / "agent-goomba/first-jump.json")),
            ("agent-top/jump", STRIP_SHA, read(OUT / "agent-top/jump.json"))]
    jobs.extend((f"edge-{launch}", edge.MOVIE_SHA, edge.config(launch)) for launch in edge.LAUNCHES)
    jobs.extend((f"recovery-{group}", recover.MOVIE_SHA, recover.config(group)) for group in (0, 1))
    batches = {name: batch(name, parent, config, rom) for name, parent, config in jobs}
    selected = (("agent-goomba/first-jump", "j6850-h1", "early-shelf-ground", (6850, 6869, 6885)),
                ("early-descent", "j6886-h5-none", "fast-descent", (6903, 6912, 6921, 6923)),
                ("recovery-0", "prefix0-pulse6947-restart6949-g6960h4", "earlier-thin-strip", (6940, 6948, 6963, 6982)),
                ("agent-top/jump", "j6960-h04", "fast-far-floor", (6939, 6960, 7001, 7040, 7044)))
    replays = {name: replay(relative, trial, name, frames, runtime) for relative, trial, name, frames in selected}
    assert (replays["fast-descent"]["checkpoints"][2]["x"], replays["fast-far-floor"]["checkpoints"][-1]["x"]) == (
        810.5625, 1118.0625)
    return dict(batches=batches, replays=replays, low_recovery=recovery_frontier())


if __name__ == "__main__":
    print(json.dumps(main(), indent=2))
