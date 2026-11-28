#!/usr/bin/env python3
"""Compare fresh jumps from two measured 8-3 lower-floor corners."""

import argparse
from itertools import product
import json
import subprocess
import sys

from drop import ACTIVE, END as DROP_END, HERE, LB, OUT, RB, ROOT, digest, h, load, rows, validate_config


START, END = 14453, 14506
SEEDS = {
    "fast": ("b14424-l10-n6", 3316.4375, 40, 140,
             "b746be0110ad39d0aef05080b04b61f5a72c317e60f0ba4f151ac9cc9b43453b"),
    "slow": ("b14424-l9-n3", 3315.4375, 0, 28,
             "a349629862fb6b1984121095456051ff67d0e52ce27dc18f4b17bbd5e529d300"),
}


def x(ram):
    return ram[0x6D] * 256 + ram[0x86] + ram[0x400] / 256


def seed(name):
    tag, position, cache, force, checksum = SEEDS[name]
    folder = OUT / "drop-001"
    report = load(folder / "run.json")
    marks = folder / "milestones.csv"
    movie = folder / "candidates" / f"{tag}.fm2"
    assert report["status"] == "complete" and report["counters"]["control_replays"] == 1
    assert digest(marks) == report["outputs_sha256"][marks.name]
    assert digest(movie) == report["candidate_sha256"][movie.name] == checksum
    row = next(row for row in rows(marks) if row["episode_id"] == tag and row["milestone_id"] == "lower-edge")
    ram = bytes.fromhex(row["ram_hex"])
    assert int(row["frame"]) == START and START < DROP_END
    assert x(ram) == position
    assert tuple(ram[address] for address in (0x0E, 0xCE, 0x1D, 0x57, 0x700, 0x705, 0x490)) == (
        8, 192, 0, 0, cache, force, 254)
    assert ram[0x0D] & 128 == 0
    return movie


def descending_band(cache, hold):
    # Predict a steering window without assuming a terrain contact.
    speed, up, down = (-5, 40, 144) if cache >= 25 else (-4, 32, 112)
    y, fraction, force = 192, 0, 0
    for age in range(1, 44):
        gravity = down if speed >= 0 or age > hold else up
        whole, fraction = divmod(fraction + force, 256)
        y += speed + whole
        acceleration, force = divmod(force + gravity, 256)
        speed += acceleration
        if speed >= 4 and force >= 128:
            speed, force = 4, 0
        if speed >= 0 and y >= 181:
            return age
    raise AssertionError("unbounded vertical schedule")


def config(name):
    trials = [dict(id="stock-repeat", edits=[])]
    for hold, launch, offset, length in product((1, 2, 4, 8), (RB, "........", LB, "RL....B."),
                                                (-2, 0, 2, 4), (1, 3, 5)):
        turn = START + descending_band(SEEDS[name][2], hold) + offset
        controls = dict.fromkeys(range(START + 1, END + 1), RB)
        controls.update(dict.fromkeys(range(turn, turn + length), LB))
        controls[START + 1] = launch
        for frame in range(START + 1, START + 1 + hold):
            controls[frame] = controls[frame][:-1] + "A"
        edits = [dict(frame=frame, length=1, buttons=mask) for frame, mask in controls.items()]
        pad = {RB: "r", "........": "n", LB: "l", "RL....B.": "lr"}[launch]
        trials.append(dict(id=f"a{hold}-{pad}-b{turn}-l{length}", edits=edits))
    assert len(trials) == 193
    when = {**ACTIVE, "0x001d": 0, "0x00ce": 192}
    milestones = [dict(id="under-floor", kind="diagnostic", start_frame=START + 1, end_frame=END,
                       when={**when, "0x006d": 12, "0x0086": {"min": 254, "max": 255}}),
                  dict(id="interior", kind="diagnostic", start_frame=START + 1, end_frame=END,
                       when={**when, "0x006d": 13})]
    return dict(schema_version=2, branch_frame=START, end_frame=END, trials=trials,
                milestones=milestones, references={}, continuations=[],
                trace_windows=[dict(start_frame=START, end_frame=END)],
                limits=dict(max_episodes=194, max_emulated_frames=25_000))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("check", "play"))
    parser.add_argument("name", choices=tuple(SEEDS))
    args = parser.parse_args()
    movie = seed(args.name)
    if args.name == "fast":
        assert digest(HERE / "candidates/lower-catch.fm2") == digest(movie)
    job = config(args.name)
    result = validate_config(job, h.read_movie(movie)[3])
    print(json.dumps(dict(seed_sha256=digest(movie), bounds=result["bounds"]), indent=2), flush=True)
    if args.action == "play":
        path = OUT / f"{args.name}.json"
        with path.open("x") as stream:
            json.dump(job, stream, indent=2)
        subprocess.run([sys.executable, str(ROOT / "scripts/try_inputs_v2.py"), "--movie", str(movie),
                        "--config", str(path), "--out", str(OUT / f"recovery-{args.name}-001"),
                        "--timeout", "150"], cwd=ROOT, check=True)


if __name__ == "__main__":
    main()
