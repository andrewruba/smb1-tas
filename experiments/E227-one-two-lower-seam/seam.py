#!/usr/bin/env python3
"""Compare the early lift landing with lower wall and warp-pipe inputs."""

import argparse
import csv
import hashlib
from itertools import product
import json
from pathlib import Path
import subprocess
import sys


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = ROOT / "local/experiments/E227"
PARENT = ROOT / "experiments/E225-one-two-earlier-lift-landing/candidates/direct-roof.fm2"
DONOR = ROOT / "experiments/E184-one-two-entrance-acceleration/candidates/shifted-wall-approach.fm2"
FLOOR_TRACE = ROOT / "local/experiments/E225/fceux-direct-roof-001/trace.csv"
WALL_TRACE = ROOT / "local/experiments/E184/phase-wall-fceux-001/trace.csv"
TILES = ROOT / "local/experiments/E025/fresh-r000-001/columns.csv"
sys.path.insert(0, str(PARENT.parents[1]))
from landing import (RETURN_TAILS, ROOM, WORLD_FOUR, check_configs, config, edits, event, harness,
                     movie_masks, read_movie, window)  # noqa: E402


BRANCH, RETURN_BRANCH, ROOF, END = 3522, 3659, 3662, 4010
JUMPS = ((3558, 2), (3558, 5), (3559, 5))
BRAKES = ((3560, 4), (3561, 4), (3562, 3))
PULSES = {
    "standard": ({3571: 3, 3578: 128, 3582: 128}, 3585),
    "earlier": ({3571: 3, 3577: 128, 3581: 128}, 3584),
    "immediate": ({3571: 128, 3575: 128, 3579: 128}, 3582),
}
RECOVERIES = ("run", "observed", "short", "long")
SHORT = (129, 65, 1, 65, 1, 1, 1, 1, 1, 1, 1, 3, 1, 3, 3, 65, 3)
LONG = (1, 65, 1, 1, 1, 1, 1, 1, 1, 1, 1, 3, 65, 3, 3, 65, 3, 1, 3, 3, 1, 3)


def check_pins():
    pins = json.loads((HERE / "definition.json").read_text())["sha256"]
    for path, expected in pins.items():
        assert harness.sha(ROOT / path) == expected, path


def buttons(mask):
    return "".join(key if mask & (1 << i) else "." for i, key in enumerate("RLDUTSBA"))


def bitmask(mask):
    return sum(1 << i for i, key in enumerate(mask) if key != ".")


def scout_masks(jump, brake, cadence, recovery, donor):
    launch, hold = jump
    left, length = brake
    pulses, restart = PULSES[cadence]
    for frame in range(BRANCH + 1, ROOF + 1):
        if frame >= restart:
            offset = frame - restart
            if recovery == "observed":
                yield donor[3584 + offset]
            elif recovery == "short" and offset < len(SHORT):
                yield buttons(SHORT[offset])
            elif recovery == "long" and offset < len(LONG):
                yield buttons(LONG[offset])
            else:
                yield "R.....B."
        elif frame >= 3571:
            yield buttons(pulses.get(frame, 0))
        else:
            pad = 66 if left <= frame < left + length else 65
            if 3538 <= frame <= 3542 or launch <= frame < launch + hold:
                pad |= 128
            yield buttons(pad)


def scout_config():
    donor = movie_masks(DONOR)
    trials = []
    for jump, brake, cadence, recovery in product(JUMPS, BRAKES, PULSES, RECOVERIES):
        masks = scout_masks(jump, brake, cadence, recovery, donor)
        name = f"j{jump[0]}h{jump[1]}-b{brake[0]}h{brake[1]}-{cadence}-{recovery}"
        trials.append({"id": name, "edits": list(edits(BRANCH + 1, masks))})
    support = {**ROOM, "0x001d": 0, "0x006d": 10}
    events = [
        event("pipe-lip", 3555, 3560, {**support, "0x00ce": 96, "0x0057": 40,
                                      "0x0086": {"min": 84, "max": 110}}),
        event("wall-stop", 3568, 3573, {**ROOM, "0x006d": 10, "0x785": 16,
                                        "0x0086": {"min": 114, "max": 127}}),
        event("lower-ground", 3568, 3605, {**support, "0x00ce": 64, "0x0086": {"min": 116, "max": 143}}),
        event("wall-crossing", 3568, 3635, {**ROOM, "0x006d": 10, "0x0086": {"min": 128, "max": 255}}),
    ]
    windows = [window(BRANCH, BRANCH), window(3555, 3560), window(3568, 3606), window(3658, ROOF)]
    return config(BRANCH, ROOF, trials, events, windows)


def terrain_check():
    sys.path.insert(0, str(ROOT / "experiments/E127-one-one-flag-contact-model"))
    import screen as model

    with TILES.open(newline="") as stream:
        columns = {int(row["world_column"]): bytes.fromhex(row["tiles_hex"]) for row in csv.DictReader(stream)
                   if (row["world"], row["level"]) == ("0", "1")}

    def tile(x, y):
        column = columns.get(x // 16)
        return column[(y - 32) // 16] if column and 32 <= y < 240 else 0

    model.tile = tile
    with WALL_TRACE.open(newline="") as stream:
        saved = {int(row["frame"]): bytes.fromhex(row["ram_hex"]) for row in csv.DictReader(stream)
                 if 3569 <= int(row["frame"]) <= 3594}
    for frame in range(3570, 3595):
        assert model.step(model.pose(saved[frame - 1]), saved[frame][0x6FC]) == (model.pose(saved[frame]), 8), frame
    with FLOOR_TRACE.open(newline="") as stream:
        floor = next(bytes.fromhex(row["ram_hex"]) for row in csv.DictReader(stream) if int(row["frame"]) == BRANCH)
    pose = model.pose(floor)
    assert (pose.movement.x16, pose.y, pose.movement.speed, pose.movement.force) == (2558 * 16, 128, 40, 232)
    observations = {}
    masks = scout_masks((3559, 5), (3560, 4), "standard", "long", movie_masks(DONOR))
    for frame, mask in enumerate(masks, BRANCH + 1):
        pose, engine = model.step(pose, bitmask(mask))
        assert engine == 8
        if frame in (3557, 3584, 3585, ROOF):
            observations[frame] = (pose.movement.x16 / 16, pose.y, pose.movement.speed)
    assert observations == {3557: (2645.5, 96, 40), 3584: (2686.25, 62, 0),
                            3585: (2686.375, 64, 2), ROOF: (2834.1875, 65, 40)}, observations
    return {"saved_wall_updates_matched": 25, "modeled_witness": observations}


def position(b):
    x = b[0x6D] * 4096 + b[0x86] * 16 + b[0x400] // 16
    return x, b[0x71A] * 256 + b[0x71C]


def qualifies(b, support):
    x, camera = position(b)
    if not all(all(state[int(addr, 16)] == value for addr, value in ROOM.items()) for state in (support, b)):
        return False
    if (support[0xCE], support[0x1D]) != (64, 0) or not 64 <= b[0xCE] <= 68 or not 24 <= b[0x57] <= 40:
        return False
    if camera < 2700:
        return False
    return (x >= 2830 * 16 + 6 and (x, camera) != (2830 * 16 + 6, 2700)) or x // 16 - camera <= 124


def eligible_movies():
    scout = OUT / "scout-001"
    manifest = json.loads((scout / "run.json").read_text())
    trace = scout / "trace.csv"
    assert manifest["status"] == "complete" and manifest["config"] == scout_config()
    assert harness.sha(trace) == manifest["outputs_sha256"][trace.name]
    observed = {}
    with trace.open(newline="") as stream:
        for row in csv.DictReader(stream):
            frame = int(row["frame"])
            if frame in (RETURN_BRANCH, ROOF) and row["episode_id"] != "baseline":
                observed.setdefault(row["episode_id"], {})[frame] = bytes.fromhex(row["ram_hex"])
    leads = [(name, states[ROOF], *position(states[ROOF])) for name, states in observed.items()
             if qualifies(states[ROOF], states[RETURN_BRANCH])]
    leads.sort(key=lambda p: (-p[3], -p[2], p[0]))
    close = [lead for lead in leads if lead[2] // 16 - lead[3] <= 124]
    choices = {}
    if close:
        name, state, _, _ = min(close, key=lambda p: (p[2] // 16 - p[3], -p[3], -p[2], p[0]))
        choices[state] = name
    for name, b, _, _ in leads:
        choices.setdefault(b, name)
    return {scout / "candidates" / (name + ".fm2"): manifest["candidate_sha256"][name + ".fm2"]
            for name in list(choices.values())[:4]}


def timing_masks(tail, shift, down):
    for frame in range(RETURN_BRANCH + 1, 3779):
        old = tail[frame + shift - 1]
        yield "..D....." if frame == down else old[:2] + "." + old[3:]


def timing_config():
    tails = {name: movie_masks(path) for name, path in RETURN_TAILS.items()}
    trials = [{"id": f"{name}-shift{shift}-down{down}",
               "edits": list(edits(RETURN_BRANCH + 1, timing_masks(tail, shift, down)))}
              for (name, tail), shift, down in product(tails.items(), range(4), (3758, 3766))]
    events = [event("warp-four", 3680, 3778, {**ROOM, "0x06d6": 4}),
              event("world-four-pipe", 3758, 3778,
                    {**WORLD_FOUR, "0x000e": 3, "0x074e": 2, "0x0750": 34, "0x0751": 0}),
              event("world-four-playable", 3920, END,
                    {**WORLD_FOUR, "0x000e": 8, "0x074e": 1, "0x0750": 194, "0x0751": 6}, "section")]
    return config(RETURN_BRANCH, END, trials, events,
                  [window(RETURN_BRANCH, 3668), window(3688, 3724), window(3755, 3770), window(3958, 3982)])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("scout", "timing"))
    parser.add_argument("movie", nargs="?", type=Path)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    check_pins()
    if args.mode == "scout":
        if args.movie is not None:
            parser.error("scout uses the pinned E225 movie")
        plan, movie, label = scout_config(), PARENT, "scout"
    else:
        if args.movie is None:
            parser.error("timing requires a qualifying E227 scout movie")
        movie = args.movie.resolve()
        assert eligible_movies().get(movie) == harness.sha(movie), "Use a qualifying exact scout export"
        plan, label = timing_config(), f"timing-{movie.stem}"
    bounds = check_configs(plan, movie)
    data = (json.dumps(plan, indent=2) + "\n").encode()
    if args.check:
        print(json.dumps({"bounds": bounds, "config_sha256": hashlib.sha256(data).hexdigest(),
                          "emulation": False, **terrain_check()}, indent=2))
        return
    OUT.mkdir(parents=True, exist_ok=True)
    path = OUT / f"{label}.json"
    path.write_bytes(data)
    subprocess.run([sys.executable, "-B", str(ROOT / "scripts/try_inputs_v2.py"), "--config", str(path),
                    "--movie", str(movie), "--out", str(OUT / f"{label}-001")], cwd=ROOT, check=True)


if __name__ == "__main__":
    main()
