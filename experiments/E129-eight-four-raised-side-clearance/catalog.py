#!/usr/bin/env python3
"""Check the raised-pipe controller batches and model their measured flat tails."""

from collections import Counter
import csv
from itertools import product
import json
import sys

from scout import BRANCH, END, HERE, HOLDS, OUT, PULSE, ROOT, SEEDS, config, digest


sys.path.insert(0, str(ROOT / "experiments/E102-eight-four-delayed-wall-landing"))
from model import NEAR, maximum_motion, screen, state_key, step  # noqa: E402


MOTION = {"speed": 0x57, "force": 0x705, "absolute": 0x700, "facing": 0x33, "moving": 0x45,
          "running_speed": 0x703, "running_timer": 0x783, "friction_hi": 0x701,
          "friction_lo": 0x702, "max_right": 0x456}


def rows(path):
    with path.open(newline="") as stream:
        yield from csv.DictReader(stream)


def state(ram):
    motion = {name: ram[address] for name, address in MOTION.items()}
    motion["speed"] = (motion["speed"] + 128) % 256 - 128
    return dict(motion, x256=(ram[0x6D] * 256 + ram[0x86]) * 256 + ram[0x400])


def point(batch, trial, frame, ram):
    movement = state(ram)
    return dict(batch=batch, trial=trial, frame=frame, x=movement["x256"] / 256, y=ram[0xCE],
                speed=movement["speed"], force=movement["force"], cached=ram[0x700], state=ram[0x1D],
                side_mask=ram[0x490], engine=ram[0x0E], down=bool(ram[0x0B] & 4),
                pointer=ram[0x750], entrance=ram[0x751])


def flat(ram):
    return (ram[0x0E], ram[0x1D], ram[0xCE], ram[0x490], ram[0x6D], ram[0xB5]) == (8, 0, 64, 255, 9, 1)


def scan(seed, hold, rom, grounded):
    label = f"{seed}-hold{hold}"
    run_dir = OUT / f"{label}-001"
    manifest = run_dir / "run.json"
    run = json.loads(manifest.read_text())
    definition = config(seed, hold)
    size = len(definition["trials"])
    assert run["status"] == "complete" and run["config"] == definition
    assert run["hashes_sha256"]["movie"] == SEEDS[seed][1] and run["hashes_sha256"]["rom"] == rom
    assert run["hashes_sha256"]["config"] == digest(OUT / f"{label}.json")
    assert run["counters"] == dict(episodes=size + 1, control_replays=1,
                                   emulated_frames=definition["limits"]["max_emulated_frames"],
                                   comparison_frames=END - BRANCH)
    assert run["distinct_movie_count"] == size + 1
    outputs = {name: digest(run_dir / name) for name in ("complete.txt", "episodes.csv", "milestones.csv", "trace.csv")}
    assert all(run["outputs_sha256"][name] == sha for name, sha in outputs.items())

    milestones, changed = Counter(), {}
    for row in rows(run_dir / "milestones.csv"):
        trial, name, frame = row["episode_id"], row["milestone_id"], int(row["frame"])
        if trial == "baseline":
            continue
        milestones[f"{name}/{frame}"] += 1
        seen = point(label, trial, frame, bytes.fromhex(row["ram_hex"]))
        if name not in changed or (-frame, seen["x"], seen["speed"]) > (
                -changed[name]["frame"], changed[name]["x"], changed[name]["speed"]):
            changed[name] = seen

    previous, compared, best = {}, 0, {}
    for row in rows(run_dir / "trace.csv"):
        trial, frame = row["episode_id"], int(row["frame"])
        ram = bytes.fromhex(row["ram_hex"])
        if frame == PULSE and trial != "baseline" and ram[0x0B] & 4 and ram[0x0E] in (3, 8):
            seen = point(label, trial, frame, ram)
            category = "down_at_pipe_height" if seen["y"] == 64 else "down_away_from_pipe_height"
            if category not in best or (seen["x"], seen["y"]) > (best[category]["x"], best[category]["y"]):
                best[category] = seen
        if flat(ram):
            current = state(ram)
            if 16172 <= frame < PULSE and 2420 * 256 <= current["x256"] < 2445 * 256:
                grounded.setdefault((frame, state_key(current)), (label, trial, current))
            before = previous.get(trial)
            if before and before[0] == frame - 1:
                pad = "".join(c if ram[0x6FC] & (1 << bit) else "." for bit, c in enumerate("RLDUTSBA"))
                assert step(before[1], pad) == current, (label, trial, frame)
                compared += 1
            previous[trial] = frame, current
    return dict(run_sha256=digest(manifest), counters=run["counters"], outputs_sha256=outputs,
                changed_histories=size, changed_milestones=dict(milestones), best_milestones=changed,
                checked_ground_steps=compared, **best)


def ground_model(states):
    screened = transitions = ties = 0
    leaders = []
    for (frame, _), (batch, trial, start) in states.items():
        if start["x256"] + maximum_motion(start["speed"], PULSE - frame) < NEAR:
            continue
        screened += 1
        count, tied, above = screen(frame, start)
        transitions += count
        ties += bool(tied)
        for end, pads in above:
            leaders.append(dict(batch=batch, trial=trial, frame=frame, start=start,
                                x=end["x256"] / 256, pads=pads))
    assert ties, "The known near miss must survive the flat-ground model."
    return dict(distinct_starts=len(states), screened=screened, transitions=transitions,
                starts_matching_near_miss=ties, leaders=leaders)


def verify(runtime):
    label, trial = "e088-hold3", "rrrr-down"
    native = OUT / f"{label}-001"
    native_report = json.loads((native / "run.json").read_text())
    observer = OUT / "fceux-three-update-arc-001"
    report = json.loads((observer / "validation.json").read_text())
    trace = observer / "trace.csv"
    assert report["status"] == "complete" and report["trace_sha256"] == digest(trace)
    assert report["hashes"]["movie"] == digest(HERE / "candidates/three-update-arc.fm2")
    assert report["hashes"]["movie"] == native_report["candidate_sha256"][f"{trial}.fm2"]
    assert report["hashes"]["emulator"] == runtime["fceux"]["binary_sha256"]
    assert report["hashes"]["rom"] == runtime["baseline"]["rom_file_sha256"]
    measured = {int(row["frame"]): bytes.fromhex(row["ram_hex"]) for row in rows(trace)}
    samples = {int(row["frame"]): bytes.fromhex(row["ram_hex"]) for row in rows(native / "trace.csv")
               if row["episode_id"] == trial}
    assert len(samples) == 17 and all(measured[f] == ram and len(ram) == 2048 for f, ram in samples.items())
    latch = next(f for f, ram in measured.items() if ram[0x0E] == 3)
    ready = next(f for f, ram in measured.items() if (ram[0x0E], ram[0x6D]) == (8, 12))
    assert (latch, ready) == (16184, 16354)
    assert all((measured[f][0x750], measured[f][0x751]) == (101, 12) for f in (latch, ready))
    assert state(measured[16183])["x256"] == NEAR and measured[16183][0x0B] & 4
    return dict(hashes=report["hashes"], trace_sha256=report["trace_sha256"], matching_ram_frames=len(samples),
                pipe_entry=latch, fish_room_ready=ready,
                checkpoints=[point(label, trial, f, measured[f]) for f in (16163, 16169, 16178, 16183, latch, ready)])


def main():
    runtime = json.loads((ROOT / "toolchain.json").read_text())
    rom = runtime["baseline"]["rom_file_sha256"]
    grounded = {}
    batches = {f"{seed}-hold{hold}": scan(seed, hold, rom, grounded) for seed, hold in product(SEEDS, HOLDS)}
    changed_milestones = Counter()
    for row in batches.values():
        changed_milestones.update(row["changed_milestones"])
    best = {name: max((row[name] for row in batches.values() if name in row),
                      key=lambda p: (p["x"], p["y"]))
            for name in ("down_at_pipe_height", "down_away_from_pipe_height")}
    return dict(batches=batches, changed_histories=sum(row["changed_histories"] for row in batches.values()),
                changed_milestones=dict(changed_milestones), best=best, ground_model=ground_model(grounded),
                original_start=verify(runtime))


if __name__ == "__main__":
    print(json.dumps(main(), indent=2))
