#!/usr/bin/env python3
"""Compare original NES acceleration remainders in the public 4-2 remake."""

import argparse
from collections import defaultdict
import json
from pathlib import Path
import subprocess
import sys


ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "local/experiments/E237"
SOURCE = ROOT / "local/experiments/E236"
MOVIE = SOURCE / "remake.fm2"
MOVIE_SHA = "5f437dd1c008536c4d2ca2a1d1a6589851c9621706de9cadd51736a8407e3f29"
SOURCE_TRACE = "ac794655726b1b0f8d1c375747815518637d6559ecca232a7750d3e8cf7e1e67"
ARCHIVE = SOURCE / "remake-001"
sys.path[:0] = [str(ROOT / "experiments/E204-four-two-preclip-force"),
                str(ROOT / "experiments/E200-four-two-clip-jump-edge"), str(ROOT / "scripts")]
from bound import (CHECKPOINT, TARGET, camera, input_class, movement, position,
                   relaxed_motion, rows, search, step, verify_control)
from phase import exit_job
from scout import UPPER_SUPPORT, digest
from try_inputs_v2 import h, validate_config


BRANCH, DEEP, SUPPORT = 6632, 6796, 6814
MAX_STARTS, MAX_MODEL = 12, 2_000_000
SPANS = ((6633, 6644, 2, 56), (6664, 6682, 1, 28),
         (6687, 6705, 1, 28), (6715, 6727, 1, 28))
OMISSIONS = tuple((frame, face, gain) for first, last, face, gain in SPANS
                  for frame in range(first, last + 1))
EARLY, LATE = OMISSIONS[:12], OMISSIONS[12:]
EXPECTED = {DEEP: (7673, 128, 0, 96, 361), SUPPORT: (7936, 112, 24, 208, 364),
            CHECKPOINT: (9016, 84, 40, 24, 431)}


def course(ram):
    return position(ram), ram[0xce], movement(ram)[0], ram[0x705], camera(ram)


def trace_position(row):
    ticks = (256 * int(row["x_page"]) + int(row["x"])) * 16 + int(row["x_sub"]) // 16
    return ticks, int(row["y"]), int(row["x_speed"]), int(row["x_force"]), (
        256 * int(row["camera_page"]) + int(row["camera_x"]))


def preparation(units):
    early = max(0, (units - len(LATE) + 1) // 2)
    return EARLY[:early] + LATE[:units - 2 * early]


def movie_and_archive():
    assert digest(MOVIE) == MOVIE_SHA
    report = json.loads((ARCHIVE / "measurement.json").read_text())
    saved = ARCHIVE / "trace.csv"
    assert report["status"] == "complete" and report["full_completion"]
    assert report["hashes"]["movie"] == MOVIE_SHA
    assert report["published_convention_frame"] == 17868
    assert report["trace_sha256"] == digest(saved) == SOURCE_TRACE
    known = {int(row["frame"]): trace_position(row) for row in rows(saved)
             if BRANCH <= int(row["frame"]) <= CHECKPOINT}
    assert {frame: known[frame] for frame in EXPECTED} == EXPECTED
    masks = [row.split("|")[2] for row in MOVIE.read_text().splitlines() if row.startswith("|")]
    for frame, _, gain in OMISSIONS:
        before, after = known[frame - 1], known[frame]
        assert after[0] - before[0] == 40 and before[2] == after[2] == 40
        assert (before[3] - after[3]) % 256 == gain and masks[frame - 1][:2] == "R."
    assert (len(EARLY), len(LATE)) == (12, 51)
    assert {sum(gain for _, _, gain in preparation(units)) % 256 for units in range(64)} == set(range(0, 256, 4))
    return masks, known


def pinned(known):
    verify = OUT / "fceux-source-001"
    path = verify / "trace.csv"
    report = json.loads((verify / "validation.json").read_text())
    toolchain = json.loads((ROOT / "toolchain.json").read_text())
    assert report["status"] == "complete" and report["hashes"]["movie"] == MOVIE_SHA
    assert report["trace_sha256"] == digest(path)
    assert report["hashes"]["rom"] == toolchain["baseline"]["rom_file_sha256"]
    assert report["hashes"]["emulator"] == toolchain["fceux"]["binary_sha256"]
    exact = {int(row["frame"]): bytes.fromhex(row["ram_hex"]) for row in rows(path)}
    assert list(exact) == list(range(BRANCH, CHECKPOINT + 1))
    assert all(course(ram) == known[frame] for frame, ram in exact.items())
    for frame, face, _ in OMISSIONS:
        before, after = exact[frame - 1], exact[frame]
        assert all((r[0x0e], r[0x57], r[0x700], r[0x33], r[0x45], r[0x490], r[0x785])
                   == (8, 40, 40, face, 1, 255, 0) and r[0x1d] in (1, 2) for r in (before, after)), frame
    assert all(exact[f][0x1d] == 0 for f in (DEEP, SUPPORT))
    return exact


def phase_job(masks):
    trials = []
    for n in range(1, 64):
        edits = [dict(frame=f, length=1, buttons="." + masks[f - 1][1:]) for f, _, _ in preparation(n)]
        trials.append(dict(id=f"phase-{n:02d}", edits=edits))
    foothold = dict(id="deep-support", kind="diagnostic", start_frame=DEEP, end_frame=DEEP,
                    when={"0x075f": 3, "0x075c": 1, "0x000e": 8, "0x001d": 0, "0x00ce": 128})
    windows = ((BRANCH, OMISSIONS[-1][0]), (6771, 6772), (DEEP, CHECKPOINT))
    return dict(schema_version=2, branch_frame=BRANCH, end_frame=CHECKPOINT, trials=trials,
                references={}, continuations=[], milestones=[foothold],
                trace_windows=[dict(start_frame=a, end_frame=b) for a, b in windows],
                limits=dict(max_episodes=64, max_emulated_frames=20_347))


def play(name, movie, job):
    validate_config(job, h.read_movie(movie)[3])
    OUT.mkdir(parents=True, exist_ok=True)
    config = OUT / f"{name}.json"
    with config.open("x") as stream:
        json.dump(job, stream, indent=2)
        stream.write("\n")
    subprocess.run([sys.executable, str(ROOT / "scripts/try_inputs_v2.py"), "--movie", str(movie),
                    "--config", str(config), "--out", str(OUT / f"{name}-001"),
                    "--timeout", "180"], cwd=ROOT, check=True)


def read_native(name, filename):
    folder = OUT / f"{name}-001"
    report = json.loads((folder / "run.json").read_text())
    path = folder / filename
    assert report["status"] == "complete" and report["counters"]["control_replays"] == 1
    assert report["outputs_sha256"][filename] == digest(path)
    return folder, report, path


def phase_roots(control):
    folder, manifest, path = read_native("phase", "trace.csv")
    observations = defaultdict(dict)
    for row in rows(path):
        observations[row["episode_id"]][int(row["frame"])] = bytes.fromhex(row["ram_hex"])
    assert len(observations) == 64
    assert all(ram == control[frame] for frame, ram in observations["baseline"].items())
    matches, states, status = {}, {}, {}
    for name, ram in observations.items():
        units = 0 if name == "baseline" else int(name.split("-")[-1])
        assert ram[BRANCH] == control[BRANCH]
        before_clip = ram[6771]
        running_gain, matches[name] = 0, True
        for frame, face, gain in preparation(units):
            running_gain += gain
            matches[name] &= (
                course(ram[frame])[:3] == course(control[frame])[:3]
                and ram[frame][0x1d] == control[frame][0x1d] and ram[frame][0x490] == 255
                and ram[frame][0x33] == face and ram[frame][0x700] == 40
                and (ram[frame][0x705] - control[frame][0x705]) % 256 == running_gain % 256
            )
        state = ram[DEEP]
        x, y, speed, force, cam = course(state)
        status[name] = dict(air_coast_verified=matches[name], preclip_force=before_clip[0x705],
                            deep=course(state), support=course(ram[SUPPORT]), checkpoint=course(ram[CHECKPOINT]))
        if not matches[name] or (state[0x0e], state[0x1d], y, speed) != (8, 0, 128, 0):
            continue
        if x < 7670 or cam > 362 or state[0x490] & 2:
            continue
        key = (x, cam, movement(state), state[0x785], state[0x490], state[0x9f],
               state[0x416], state[0x433], state[0x70a])
        states.setdefault(key, name)
    leaders = sorted(states.items(), key=lambda item: (item[1] != "baseline", -item[0][0],
                                                        item[0][1], item[1]))[:MAX_STARTS]
    selected = []
    for _, name in leaders:
        movie = MOVIE if name == "baseline" else folder / "candidates" / f"{name}.fm2"
        if name != "baseline":
            assert manifest["candidate_sha256"][movie.name] == digest(movie)
        selected.append((name, movie))
    assert selected and selected[0][0] == "baseline"
    return selected, status, len(states)


def pace(control, selected):
    prior, checks = verify_control()
    assert checks == 29
    for frame in range(SUPPORT + 1, CHECKPOINT + 1):
        before, after = control[frame - 1], control[frame]
        assert all(r[0x0e] == 8 and r[0x490] == 255 and r[0x704] == 0 for r in (before, after))
        raw = after[0x6fc]
        grounded = before[0x1d] == 0
        jump = grounded and bool(raw & ~before[0x0d] & 128)
        expected = step(movement(before), *input_class(raw, grounded, grounded and not jump))
        assert expected == movement(after) and position(after) == position(before) + expected[0], frame
    measured = [("baseline", "baseline", SUPPORT, control[SUPPORT])]
    if selected:
        for name, _ in selected:
            _, _, path = read_native(f"exit-{name}", "milestones.csv")
            measured.extend((name, row["episode_id"], int(row["frame"]), bytes.fromhex(row["ram_hex"]))
                            for row in rows(path) if row["milestone_id"] == UPPER_SUPPORT["id"])
    distinct, reports = {}, []
    for batch, episode, frame, ram in measured:
        x, y, speed, force, cam = course(ram)
        timer = ram[0x785]
        if ram[0x490] != 255 or y != 112 or ram[0x704]:
            continue
        offset = (x + relaxed_motion(speed, max(0, timer - 1))) // 16 - cam
        if offset < 132 or x + relaxed_motion(speed, CHECKPOINT - frame) < TARGET:
            continue
        distinct.setdefault((frame, x, cam, movement(ram), timer), (batch, episode))
    total = 0
    for (frame, x, cam, state, timer), (batch, episode) in distinct.items():
        maximum, updates = search(frame, x, state, MAX_MODEL - total)
        total += updates
        reports.append(dict(batch=batch, episode=episode, frame=frame, x=x / 16, camera=cam,
                            speed=state[0], force=state[1], side_timer=timer, modeled_x=maximum / 16,
                            qualifies=maximum >= TARGET))
    return dict(control_prior_trace=prior, verified_older_updates=checks,
                verified_remake_updates=CHECKPOINT - SUPPORT, transitions=total,
                measured_distinct=len(distinct), supports=reports)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("check", "support", "phase", "exit", "bound"))
    stage = parser.parse_args().stage
    masks, known = movie_and_archive()
    if stage == "check":
        validate_config(phase_job(masks), h.read_movie(MOVIE)[3])
        validate_config(exit_job(), h.read_movie(MOVIE)[3])
        print("Checked 63 coast schedules, the remake input and measured clip checkpoints.")
        return
    control = pinned(known)
    if stage == "support":
        result = pace(control, [])
    elif stage == "phase":
        play("phase", MOVIE, phase_job(masks))
        return
    else:
        selected, observed, count = phase_roots(control)
        if stage == "exit":
            for label, movie in selected:
                play(f"exit-{label}", movie, exit_job())
            return
        result = dict(phase=observed, distinct_deep_supports=count,
                      selected=[name for name, _ in selected], pace=pace(control, selected))
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
