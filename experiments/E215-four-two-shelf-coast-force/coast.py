#!/usr/bin/env python3
"""Compare recorded Super Mario Bros. 4-2 coast and brick-contact inputs."""

import argparse
from collections import Counter
import csv
from hashlib import file_digest
from itertools import product
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory


ROOT = Path(__file__).resolve().parents[2]
CANDIDATES = ROOT / "experiments/E130-four-two-shelf-descent/candidates"
ARCHIVE = ROOT / "local/experiments/E130"
OUT = ROOT / "local/experiments/E215"
PARENT = CANDIDATES / "earlier-thin-strip.fm2"
HARNESS = ROOT / "scripts/try_inputs_v2.py"
SOURCE = ROOT / "external/smb1-disassembly/src/prg.asm"
INPUTS = {
    "earlier-thin-strip": (
        "8f7383ad1a6bfaf27d02fb0dfaa5644dec7c782ae02233d9712ee326f802aa60",
        "81f2128aba76ab06d01dddcae79cdd486e2689d303c6bd8ae9560e3546b0b173",
    ),
    "early-shelf-ground": (
        "65669e2b491a168e0289148222e5e86699d0b5f7e17d3488f5490a672f17c5e6",
        "400ee15306b9515f064b570879566ebdeec39da974708a06eb81704faf863833",
    ),
    "fast-descent": (
        "fd9ade2042b3dfac28a0e0df5a33a52f935c3291e4c2d1887a8e5ec1e414df16",
        "1e00092895f93ca5ebcf482e10404e35dd59b833e454cfb2e135c32a7824b64f",
    ),
}
HARNESS_SHA = "07ecd93be8ae9d95252d8dbef9f5d01f26a57892f14695f63b66189afa3de06a"
SOURCE_SHA = "01045d7224bf75aea8012047d2cc58505366c0e717b687fda1b1c1a84488a137"
BRANCH, PHASE_END, END = 6850, 6922, 6982
CAP_WINDOWS = ((6851, 6885), (6887, 6921))
CAP_UPDATES = tuple(frame for start, end in CAP_WINDOWS for frame in range(start, end + 1))
FORCE_STEP, TARGET_X, SEPARATION = 228, 14586, 132
SIDE_PULSE, RESTART = 6947, 6949
ROOM = {"0x075f": 3, "0x075c": 1, "0x0770": 1, "0x0772": 3,
        "0x000e": 8, "0x074e": 2, "0x00b5": 1}


def digest(path):
    with path.open("rb") as stream:
        return file_digest(stream, "sha256").hexdigest()


def input_rows(movie):
    return [line.split("|") for line in movie.read_text().splitlines() if line.startswith("|")]


def rows(path):
    with path.open(newline="") as stream:
        for row in csv.DictReader(stream):
            yield row.get("episode_id"), int(row["frame"]), bytes.fromhex(row["ram_hex"])


def world_x(ram):
    assert ram[0x400] % 16 == 0
    return (ram[0x6D] * 256 + ram[0x86]) * 16 + ram[0x400] // 16


def camera(ram):
    return ram[0x71A] * 256 + ram[0x71C]


def pose(frame, ram):
    speed = ram[0x57]
    return dict(frame=frame, x=world_x(ram) / 16, y=ram[0xCE], camera=camera(ram),
                separation=world_x(ram) // 16 - camera(ram), speed=speed if speed < 128 else speed - 256,
                force=ram[0x705], side_timer=ram[0x785], collision=ram[0x490], state=ram[0x1D])


def baseline():
    assert digest(HARNESS) == HARNESS_SHA and digest(SOURCE) == SOURCE_SHA
    toolchain = json.loads((ROOT / "toolchain.json").read_text())
    traces = {}
    movies = {}
    for label, (movie_hash, trace_hash) in INPUTS.items():
        movie = CANDIDATES / f"{label}.fm2"
        folder = ARCHIVE / f"fceux-{label}-001"
        trace_path = folder / "trace.csv"
        receipt = json.loads((folder / "validation.json").read_text())
        assert receipt["status"] == "complete"
        assert receipt["hashes"]["movie"] == digest(movie) == movie_hash
        assert receipt["trace_sha256"] == digest(trace_path) == trace_hash
        assert receipt["hashes"]["emulator"] == toolchain["fceux"]["binary_sha256"]
        assert receipt["hashes"]["rom"] == toolchain["baseline"]["rom_file_sha256"]
        movies[label] = input_rows(movie)
        traces[label] = {frame: ram for _, frame, ram in rows(trace_path)}
    parent = movies["earlier-thin-strip"]
    left, right = traces["early-shelf-ground"], traces["fast-descent"]
    finish = traces["earlier-thin-strip"]
    assert parent[:6885] == movies["early-shelf-ground"][:6885]
    assert parent[:6922] == movies["fast-descent"][:6922]
    assert left[6885] == right[6885] and right[6922] == finish[6922]
    for (first, last), trace in zip(CAP_WINDOWS, (left, right)):
        for frame in range(first, last + 1):
            before, after = trace[frame - 1], trace[frame]
            assert parent[frame - 1][2][0] == "R" and parent[frame - 1][2][1] == ".", frame
            assert before[0x1D] in (1, 2) and before[0x490] == 255, frame
            assert all((sample[0x57], sample[0x700], sample[0x33], sample[0x45]) == (40, 40, 1, 1)
                       for sample in (before, after)), frame
            assert world_x(after) - world_x(before) == 40, frame
            assert after[0x705] == (before[0x705] + FORCE_STEP) & 255, frame
    assert right[PHASE_END][0x705] == 44
    assert (world_x(finish[6963]), camera(finish[6963]), finish[6963][0x785]) == (14028, 745, 1)
    assert (world_x(finish[END]), camera(finish[END]), finish[END][0x57]) == (14669, 785, 40)
    line = {**left, **right}
    return parent, line


def schedules(parent):
    assert len(CAP_UPDATES) == 70
    assert parent[SIDE_PULSE - 1][2] == parent[RESTART - 1][2] == "R.....B."
    assert all(parent[frame - 1][2] == "......B." for frame in (6946, 6948))
    plans = {}
    for count, pulse in product(range(64), (6946, SIDE_PULSE, 6948)):
        if count == 0 and pulse == SIDE_PULSE:
            continue
        omitted = CAP_UPDATES[len(CAP_UPDATES) - count:]
        pads = {frame: "." + parent[frame - 1][2][1:] for frame in omitted}
        if pulse != SIDE_PULSE:
            pads.update({SIDE_PULSE: "......B.", pulse: "R.....B."})
        assert all(mask[1:] == parent[frame - 1][2][1:] for frame, mask in pads.items())
        plans[f"coast-{count:02d}-right-{pulse}"] = pads
    assert len({tuple(sorted(pads.items())) for pads in plans.values()}) == len(plans) == 191
    assert {(44 - count * FORCE_STEP) & 255 for count in range(64)} == set(range(0, 256, 4))
    return plans


def configuration(plans):
    def window(start, end):
        return dict(start_frame=start, end_frame=end)

    return dict(
        schema_version=2, branch_frame=BRANCH, end_frame=END,
        trials=[dict(id=label, edits=[dict(frame=frame, length=1, buttons=mask)
                                     for frame, mask in sorted(pads.items())]) for label, pads in plans.items()],
        milestones=[
            dict(id="last-held-update", kind="diagnostic", **window(RESTART, END),
                 when={**ROOM, "0x0785": 1}),
            dict(id="running-approach", kind="diagnostic", **window(END, END),
                 when={**ROOM, "0x006d": 3, "0x0086": {"min": 143, "max": 255}}),
        ],
        references={}, continuations=[],
        trace_windows=[window(BRANCH + 1, PHASE_END), window(6939, END)],
        limits=dict(max_episodes=len(plans) + 1,
                    max_emulated_frames=BRANCH + (len(plans) + 2) * (END - BRANCH)),
    )


def inspect(plans, line):
    folder = OUT / "coast-001"
    manifest = folder / "run.json"
    trace = folder / "trace.csv"
    report = json.loads(manifest.read_text())
    assert report["status"] == "complete"
    assert report["counters"]["episodes"] == len(plans) + 1 and report["counters"]["control_replays"] == 1
    assert report["outputs_sha256"][trace.name] == digest(trace)

    unchanged_motion = set(plans)
    matching_force = set(plans)
    shelf, last_contact, held, finish = {}, {}, {}, {}
    forces = set()
    prior_camera = {}
    # Match position, height, speed, direction, state and camera separately from force.
    shape = (0x6D, 0x86, 0x400, 0xCE, 0x57, 0x700, 0x33, 0x45, 0x1D, 0x71A, 0x71C,
             0x09F, 0x433, 0x416, 0x70A, 0x490, 0x785)
    for label, frame, ram in rows(trace):
        if label in plans and frame <= PHASE_END:
            reference = line[frame]
            if any(ram[offset] != reference[offset] for offset in shape):
                unchanged_motion.discard(label)
            count = sum(stamp <= frame and stamp <= PHASE_END for stamp in plans[label])
            if ram[0x705] != (reference[0x705] - count * FORCE_STEP) & 255:
                matching_force.discard(label)
        if frame == PHASE_END:
            shelf[label] = pose(frame, ram)
            if label in plans:
                forces.add(ram[0x705])
        if frame < 6939:
            continue
        previous = prior_camera.get(label)
        prior_camera[label] = camera(ram)
        if not all(ram[int(key, 16)] == value for key, value in ROOM.items()):
            continue
        if ram[0x785] == 16:
            last_contact[label] = pose(frame, ram)
        if frame >= RESTART and ram[0x785] == 1 and previous == camera(ram):
            held[label] = pose(frame, ram)
        if frame == END:
            finish[label] = pose(frame, ram)

    assert all(set(samples) == {*plans, "baseline"} for samples in (shelf, last_contact, held, finish))
    qualified = sorted(label for label in plans if finish[label]["x"] * 16 >= TARGET_X
                       and finish[label]["separation"] >= SEPARATION)
    leaders = sorted(plans, key=lambda label: (-finish[label]["separation"], -finish[label]["x"], label))
    best_hold = min(plans, key=lambda label: (-held[label]["separation"], -held[label]["x"], label))
    farthest = max(plans, key=lambda label: finish[label]["x"])

    def result(label):
        return dict(episode=label, shelf=shelf[label], last_contact=last_contact[label], held=held[label],
                    end=finish[label],
                    movie_sha256=report["candidate_sha256"][f"{label}.fm2"])

    return dict(
        counters=report["counters"], run_manifest_sha256=digest(manifest), trace_sha256=digest(trace),
        retained_capped_histories=len(unchanged_motion), matched_force_histories=len(matching_force),
        force_residues_count=len(forces), baseline=result("baseline"),
        changed_held_separations=dict(sorted(Counter(held[label]["separation"] for label in plans).items())),
        changed_end_separations=dict(sorted(Counter(finish[label]["separation"] for label in plans).items())),
        changed_position_passes=sum(finish[label]["x"] * 16 >= TARGET_X for label in plans),
        changed_held_132=sum(held[label]["separation"] >= SEPARATION for label in plans),
        qualified=[result(label) for label in qualified], farthest_end=result(farthest),
        best_end=result(leaders[0]), best_hold_episode=best_hold,
        best_changed_coast=result(next(label for label in leaders if not label.startswith("coast-00-"))),
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("check", "play", "inspect"))
    action = parser.parse_args().action
    parent, line = baseline()
    plans = schedules(parent)
    if action == "inspect":
        print(json.dumps(inspect(plans, line), indent=2))
        return
    config = configuration(plans)
    command = [sys.executable, str(HARNESS), "--movie", str(PARENT)]
    if action == "check":
        with TemporaryDirectory() as folder:
            config_path = Path(folder) / "coast.json"
            config_path.write_text(json.dumps(config, indent=2) + "\n")
            subprocess.run([*command, "--config", str(config_path), "--check"], cwd=ROOT, check=True)
        return
    OUT.mkdir(parents=True, exist_ok=True)
    config_path = OUT / "coast.json"
    with config_path.open("x") as stream:
        stream.write(json.dumps(config, indent=2) + "\n")
    subprocess.run([*command, "--config", str(config_path), "--out", str(OUT / "coast-001"),
                    "--timeout", "180"], cwd=ROOT, check=True)


if __name__ == "__main__":
    main()
