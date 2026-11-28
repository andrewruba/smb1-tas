#!/usr/bin/env python3
"""Check or replay bounded 1-2 middle-pipe plant clearances."""

import argparse
import csv
from hashlib import file_digest, sha256
from itertools import product
import json
from pathlib import Path
import subprocess
import sys


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = ROOT / "local/experiments/E231"
E227 = ROOT / "local/experiments/E227"
LANDING_DIR = ROOT / "experiments/E225-one-two-earlier-lift-landing"
sys.path.insert(0, str(LANDING_DIR))
from landing import ROOM, WORLD_FOUR, check_configs, config, edits, event, movie_masks, window  # noqa: E402


ROOF = ROOT / "experiments/E227-one-two-lower-seam/candidates/faster-lower-roof.fm2"
E188 = ROOT / "experiments/E188-one-two-roof-launch/candidates/activation-leader.fm2"
NATIVE_REBOUND = E227 / "timing-j3559h5-b3560h4-standard-long-001"
REBOUND = NATIVE_REBOUND / "candidates/activation-shift2-down3758.fm2"
CASES = {"roof": (ROOF, 3658), "rebound": (REBOUND, 3698)}
HARNESS = ROOT / "scripts/try_inputs_v2.py"
PINS = {
    ROOF: "95d9e5dfc33fcb0b9f69b0739692aea523a11533f34b87d0c512875e52b7f8d3",
    E188: "a3d99140b7864e242dc44612623a0d0473a0cd47904ec1ae4ea1b16d04a1c0f7",
    REBOUND: "c2354eb2ce2f65d8a94ad65115fa6670db5828445e16d23477acd228f4deb6d7",
    HARNESS: "07ecd93be8ae9d95252d8dbef9f5d01f26a57892f14695f63b66189afa3de06a",
    LANDING_DIR / "landing.py": "287ca561d4de0be2481d1b6a28495788776d04812214921ec996b93939e36c6e",
    ROOT / "external/smb1-disassembly/src/prg.asm": "01045d7224bf75aea8012047d2cc58505366c0e717b687fda1b1c1a84488a137",
}
ARCHIVES = {
    "j3559h5-b3560h4-standard-long": "cdcdb479925e0e4da20af072ad245d2a2f1c904b0f7614a75edc89bd32e4005a",
    "j3559h5-b3560h4-standard-short": "6c425a8356bfab8bba163d00577ec09ecd052002c0d246f12e40fd44c8f64a34",
    "j3559h5-b3561h4-standard-long": "5891f6b9715b02386727deafc8410e7db72e50f4072dde32aed0402ed42d9ab3",
    "j3559h5-b3561h4-standard-short": "638816a1dff49e0e517a55ba93e5049f54f6f4a1d20d7c93b89b2a137d86cf1c",
}
REPLAYS = {
    ROOF: (E227 / "fceux-lower-roof-001", "54650730cd02df193127829ccd77b1c53d2fabf548a0618c5d4a896a6c71fb5d"),
    E188: (ROOT / "local/experiments/E188/activation-fceux-001",
           "042f9c40a4076bcac38d34865e0170e2d9775823b5611380d283652bdc395c7a"),
}
RB, LB, LR, DOWN = "R.....B.", ".L....B.", "RL......", "..D....."
END, LAST_EDIT = 4010, 3778


def digest(path):
    with path.open("rb") as stream:
        return file_digest(stream, "sha256").hexdigest()


def rows(path):
    with path.open(newline="") as stream:
        for row in csv.DictReader(stream):
            yield row.get("episode_id"), int(row["frame"]), bytes.fromhex(row["ram_hex"])


def pose(ram):
    return (ram[0x6D] * 256 + ram[0x86] + ram[0x400] / 256, ram[0xCE], ram[0x57],
            ram[0x1D], ram[0x0E], ram[0x71A] * 256 + ram[0x71C], ram[0x6D6])


def references():
    for path, expected in PINS.items():
        assert digest(path) == expected, path
    runtime = json.loads((ROOT / "toolchain.json").read_text())
    saved = {}
    for movie, (folder, expected) in REPLAYS.items():
        trace = folder / "trace.csv"
        receipt = json.loads((folder / "validation.json").read_text())
        assert receipt["status"] == "complete" and receipt["trace_sha256"] == digest(trace) == expected
        assert receipt["hashes"]["movie"] == PINS[movie]
        assert receipt["hashes"]["emulator"] == runtime["fceux"]["binary_sha256"]
        assert receipt["hashes"]["rom"] == runtime["baseline"]["rom_file_sha256"]
        saved[movie] = {frame: ram for _, frame, ram in rows(trace)}

    preflight = {}
    target = "activation-shift2-down3758"
    for name, expected in ARCHIVES.items():
        folder = E227 / f"timing-{name}-001"
        trace = folder / "trace.csv"
        manifest = json.loads((folder / "run.json").read_text())
        assert manifest["status"] == "complete" and manifest["outputs_sha256"][trace.name] == digest(trace) == expected
        active = {frame: ram for trial, frame, ram in rows(trace) if trial == target}
        assert pose(active[3698])[1:5] == (128, 40, 0, 8)
        assert pose(active[3699])[2:5] == (0, 1, 11)
        preflight[name] = dict(last_support_x=pose(active[3698])[0], first_injury_frame=3699)
        if folder == NATIVE_REBOUND:
            assert manifest["candidate_sha256"][f"{target}.fm2"] == PINS[REBOUND]
            assert saved[ROOF][3659] == active[3659]
            assert pose(active[3698]) == (2924.1875, 128, 40, 0, 8, 2794, 1)
            assert active[3698][0x33] == 1 and active[3698][0x0D] & 128 == 0
            assert pose(active[3699]) == (2926.6875, 128, 0, 1, 11, 2796, 1)
            assert any(active[3699][0x0F + index] and active[3699][0x16 + index] == 13
                       and active[3699][0x6E + index] * 256 + active[3699][0x87 + index] == 2920
                       and active[3699][0xCF + index] == 146 for index in range(5))
    assert pose(saved[ROOF][3658]) == (2824.1875, 64, 40, 0, 8, 2694, 1)
    assert pose(saved[ROOF][3659]) == (2826.6875, 64, 40, 0, 8, 2696, 1)
    assert pose(saved[E188][3699]) == (2922.875, 126, 40, 1, 8, 2792, 1)
    assert pose(saved[E188][3709]) == (2947.875, 129, 40, 2, 8, 2817, 4)
    assert movie_masks(REBOUND)[3697] == RB
    return preflight


def openings(case):
    if case == "roof":
        for (launch, facing_left), hold, (brake, length) in product(
                ((3659, False), (3660, False), (3660, True)), (3, 4, 5),
                ((0, 0), (3679, 1), (3679, 2), (3694, 1), (3694, 2))):
            opening = {frame: RB[:-1] + "A" for frame in range(launch, launch + hold)}
            opening.update({frame: LB for frame in range(brake, brake + length)})
            if facing_left:
                opening[3659] = LB
            yield f"j{launch}-a{hold}-face{int(facing_left)}-b{brake}x{length}", opening
        return

    for hold, direction in product(range(1, 6), ("right", "running", "left-edge", "neutral-edge")):
        filling = "R......A" if direction == "right" else "R.....BA"
        opening = dict.fromkeys(range(3699, 3699 + hold), filling)
        if direction in ("left-edge", "neutral-edge"):
            opening[3699] = ".L.....A" if direction == "left-edge" else ".......A"
        yield f"bounce-a{hold}-{direction}", opening


def schedules(case):
    start = CASES[case][1] + 1
    turns = [(frame, hop, False) for frame, hop in product((3704, 3707, 3710), (False, True))]
    turns.append((3704, True, True))
    for (name, opening), (turn, return_hop, cap_prep) in product(openings(case), turns):
        controls = dict.fromkeys(range(start, turn), RB)
        controls.update(dict.fromkeys(range(turn, LAST_EDIT + 1), LB))
        controls.update(opening)
        if cap_prep:
            controls[turn] = LR
        if return_hop:
            controls.update(dict.fromkeys(range(3735, 3739), ".L....BA"))
        controls[3758] = controls[3766] = DOWN
        label = f"{name}-turn{turn}-hop{int(return_hop)}-cap{int(cap_prep)}"
        yield {"id": label, "edits": list(edits(start, (controls[frame] for frame in range(start, LAST_EDIT + 1))))}


def plan(case):
    branch = CASES[case][1]
    events = [
        event("middle-support", max(branch + 1, 3693), 3715,
              {**ROOM, "0x001d": 0, "0x00ce": 128, "0x006d": 11, "0x0086": {"min": 83, "max": 124}}),
        event("past-plant-live", max(branch + 1, 3694), 3720,
              {**ROOM, "0x006d": 11, "0x0086": {"min": 119, "max": 150}}),
        event("warp-four", max(branch + 1, 3680), LAST_EDIT, {**ROOM, "0x06d6": 4}),
        event("world-four-pipe", 3758, LAST_EDIT,
              {**WORLD_FOUR, "0x000e": 3, "0x074e": 2, "0x0750": 34, "0x0751": 0}),
        event("world-four-playable", 3920, END,
              {**WORLD_FOUR, "0x000e": 8, "0x074e": 1, "0x0750": 194, "0x0751": 6}, "section"),
    ]
    if case == "rebound":
        events[0]["previous"] = {"0x001d": {"min": 1, "max": 2}}
    windows = ([window(3658, 3666), window(3693, 3714)] if case == "roof" else [window(3698, 3714)])
    windows.extend((window(3733, 3738), window(3757, 3767), window(3958, 3982)))
    return config(branch, END, list(schedules(case)), events, windows)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("check", "play"))
    parser.add_argument("case", choices=tuple(CASES))
    args = parser.parse_args()
    preflight = references()
    movie, _ = CASES[args.case]
    configuration = plan(args.case)
    bounds = check_configs(configuration, movie)
    assert len(configuration["trials"]) == (315 if args.case == "roof" else 140)
    data = (json.dumps(configuration, indent=2) + "\n").encode()
    if args.action == "check":
        print(json.dumps(dict(emulation=False, bounds=bounds, config_sha256=sha256(data).hexdigest(),
                              previous_contacts=preflight), indent=2))
        return
    OUT.mkdir(parents=True, exist_ok=True)
    run = "rebound-002" if args.case == "rebound" else "roof-001"
    path = OUT / ("rebound-002.json" if args.case == "rebound" else "roof.json")
    with path.open("xb") as stream:
        stream.write(data)
    subprocess.run([sys.executable, "-B", str(HARNESS), "--config", str(path), "--movie", str(movie),
                    "--out", str(OUT / run), "--timeout", "240"], cwd=ROOT, check=True)


if __name__ == "__main__":
    main()
