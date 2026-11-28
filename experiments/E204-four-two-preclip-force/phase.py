#!/usr/bin/env python3
"""Prepare acceleration phases with controller inputs before the NES 4-2 clip."""

import argparse
from concurrent.futures import ThreadPoolExecutor
from itertools import product
import json
from pathlib import Path
import subprocess
import sys


ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "experiments/E200-four-two-clip-jump-edge"))
from bound import CHECKPOINT, TARGET, camera, movement, position, relaxed_motion, rows, search, verify_control
from scout import PARENTS, SEEDS, START, config as exit_config, digest


OUT = ROOT / "local/experiments/E204"
PARENT = PARENTS / "wider-approach.fm2"
BRANCH, LAST_DOUBLE, SINGLE = 6647, 6678, 6720
PHASE_TRACE = (6771, 6772, 6789, START)
MAX_STARTS, MAX_MODEL = 12, 2_000_000


def initial():
    assert digest(PARENT) == SEEDS["wider"]
    buttons = [row.split("|")[2] for row in PARENT.read_text().splitlines() if row.startswith("|")]
    trials = []
    for count, single in product(range(32), (0, 1)):
        if count == single == 0:
            continue
        frames = list(range(LAST_DOUBLE + 1 - count, LAST_DOUBLE + 1))
        if single:
            frames.append(SINGLE)
        edits = []
        for frame in frames:
            pad = buttons[frame - 1]
            assert pad[0] == "R"
            edits.append(dict(frame=frame, length=1, buttons="." + pad[1:]))
        trials.append(dict(id=f"phase-{count:02d}-{single}", edits=edits))
    foothold = dict(id="deep-support", kind="diagnostic", start_frame=START, end_frame=START,
                    when={"0x075f": 3, "0x075c": 1, "0x000e": 8, "0x001d": 0, "0x00ce": 128})
    assert len(trials) == 63
    return dict(schema_version=2, branch_frame=BRANCH, end_frame=START, trials=trials, references={},
                continuations=[], milestones=[foothold],
                trace_windows=[dict(start_frame=frame, end_frame=frame) for frame in PHASE_TRACE],
                limits=dict(max_episodes=len(trials) + 1, max_emulated_frames=16_332))


def run(label, movie, job, *, check=False):
    filename = OUT / f"{label}.json"
    filename.write_text(json.dumps(job, indent=2) + "\n")
    tail = ["--check"] if check else ["--out", str(OUT / f"{label}-001")]
    subprocess.run([sys.executable, str(ROOT / "scripts/try_inputs_v2.py"), "--movie", str(movie),
                    "--config", str(filename), *tail], cwd=ROOT, check=True)


def archive(label):
    folder = OUT / f"{label}-001"
    manifest = folder / "run.json"
    report = json.loads(manifest.read_text())
    assert report["status"] == "complete" and report["counters"]["control_replays"] == 1
    trace = folder / "trace.csv"
    assert digest(trace) == report["outputs_sha256"]["trace.csv"]
    return folder, report, trace


def roots():
    folder, report, trace = archive("phase")
    by_state, shapes = {}, {}
    for row in rows(trace):
        frame = int(row["frame"])
        episode = row["episode_id"]
        ram = bytes.fromhex(row["ram_hex"])
        if frame in (6771, START):
            shapes.setdefault(episode, {})[frame] = (position(ram) / 16, ram[0x57], ram[0x705], camera(ram))
        if (frame == START and ram[0x0E] == 8 and ram[0x1D] == 0 and ram[0xCE] == 128
                and position(ram) >= 7670 and camera(ram) <= 362 and ram[0x57] == 0 and not ram[0x490] & 2):
            key = (position(ram), camera(ram), movement(ram), ram[0x785], ram[0x490],
                   ram[0x9F], ram[0x416], ram[0x433], ram[0x70A])
            by_state.setdefault(key, episode)
    starts = []
    for key, episode in sorted(by_state.items(), reverse=True)[:MAX_STARTS]:
        movie = PARENT if episode == "baseline" else folder / "candidates" / f"{episode}.fm2"
        expected = SEEDS["wider"] if episode == "baseline" else report["candidate_sha256"][movie.name]
        assert digest(movie) == expected
        starts.append((episode, movie, key))
    assert starts
    return starts, shapes, len(by_state)


def exit_job():
    direct = exit_config(6797)
    all_trials = []
    for launch in (6797, 6798):
        for trial in exit_config(launch)["trials"]:
            if trial["id"].endswith(("-a1", "-a2")):
                all_trials.append(dict(trial, id=f"j{launch}-{trial['id']}"))
    assert len(all_trials) == 160
    return dict(direct, trials=all_trials, limits=dict(max_episodes=161, max_emulated_frames=10_684))


def result():
    compared_trace, count = verify_control()
    started, phase_shapes, recovered = roots()
    batches, promising = {}, {}
    for root, movie, key in started:
        folder, report, _ = archive(f"exit-{root}")
        milestones = folder / "milestones.csv"
        assert digest(milestones) == report["outputs_sha256"]["milestones.csv"]
        candidates = [(int(row["frame"]), row["episode_id"], bytes.fromhex(row["ram_hex"]))
                      for row in rows(milestones)]
        supported = []
        for frame, episode, ram in candidates:
            x, cam, state, timer = position(ram), camera(ram), movement(ram), ram[0x785]
            if (x + relaxed_motion(state[0], max(0, timer - 1))) // 16 - cam < 132:
                continue
            projected = x + relaxed_motion(state[0], CHECKPOINT - frame)
            supported.append((projected, x, cam, frame, episode))
            if projected >= TARGET:
                assert ram[0x490] == 255 and ram[0x704] == 0
                source = movie if episode == "baseline" else folder / "candidates" / f"{episode}.fm2"
                promising.setdefault((frame, x, cam, state, timer), source.relative_to(ROOT).as_posix())
        batches[root] = dict(branch_state=key, movie_sha256=digest(movie),
                             manifest_sha256=digest(folder / "run.json"),
                             milestone_sha256=digest(milestones), supports=len(candidates),
                             maximum_coarse=max(supported, default=None))
    scored, explored = [], 0
    for (frame, x, cam, state, timer), movie in promising.items():
        best, transitions = search(frame, x, state, MAX_MODEL - explored)
        explored += transitions
        scored.append(dict(frame=frame, x=x / 16, camera=cam, force=state[1], speed=state[0],
                           side_timer=timer, arithmetic_maximum=best / 16, meets_target=best >= TARGET,
                           movie=movie, sha256=digest(ROOT / movie)))
    scored.sort(key=lambda row: (-row["arithmetic_maximum"], -row["x"], row["camera"], row["movie"]))
    folder, _, trace = archive("phase")
    return dict(phase_manifest_sha256=digest(folder / "run.json"), phase_trace_sha256=digest(trace),
                distinct_6771_forces=sorted({state[6771][2] for state in phase_shapes.values()}),
                distinct_deep_supports=recovered, checked_control_updates=count, control_trace_sha256=compared_trace,
                batches=batches, modeled_transitions=explored, supports=scored)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("step", choices=("check", "phase", "exit", "bound"))
    args = parser.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    if args.step in {"phase", "check"}:
        run("phase", PARENT, initial(), check=args.step == "check")
    elif args.step == "exit":
        job = exit_job()
        selected, _, _ = roots()
        with ThreadPoolExecutor(max_workers=4) as pool:
            jobs = [pool.submit(run, f"exit-{name}", movie, job) for name, movie, _ in selected]
            for pending in jobs:
                pending.result()
    else:
        print(json.dumps(result(), indent=2))


if __name__ == "__main__":
    main()
