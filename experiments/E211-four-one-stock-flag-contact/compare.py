#!/usr/bin/env python3
"""Compare effective controller choices near the stock NES 4-1 flag."""

import argparse
from dataclasses import replace
import json
from pathlib import Path
import subprocess
import sys


ROOT = Path(__file__).resolve().parents[2]
LOCAL = ROOT / "local/experiments"
OUT = LOCAL / "E211"
sys.path[:0] = [str(ROOT / "experiments/E167-one-one-early-stair-input-screen"),
                str(ROOT / "scripts")]
import screen_contact as contact
from try_inputs_v2 import h, validate_config


BRANCH, LAST, END = 5417, 5428, 6605
OFFSET = 432
MAX_STATES, MAX_TRANSITIONS = 350_000, 4_000_000
COLUMNS = LOCAL / "E025/fresh-r000-001/columns.csv"
CASES = {
    "stock": (ROOT / "movies/reference/happylee-smb-warps-1715M.fm2",
              "66f28af696f95f642ae962829d51a4d7071ee3255cf39b277c84c6f3ff6e191b",
              LOCAL / "E043/r000-001/ram.csv",
              "ece0537e34dfcae517852232f5076e19d822adf35daeabf41a359481455b9329", 5424),
    "brick": (ROOT / "experiments/E199-four-one-late-brick-flag/candidates/cached-floor.fm2",
              "55ae816496353f98b5315fb2a72b3161d0ea99cc923dc61ec77cec4f88d084e6",
              LOCAL / "E199/fceux-cached-floor-001/trace.csv",
              "8977742f0c95bf9a8cfb541f04257fcc32c19559ae077bd44abbdefd7c819878", 5427),
}
SURFACE = {"0x075f": 3, "0x075c": 0, "0x0770": 1, "0x0772": 3,
           "0x074e": 1, "0x0750": 194, "0x0751": 6}
NEXT = {**SURFACE, "0x075c": 1, "0x074e": 2, "0x0750": 65, "0x000e": 8}


def translate(ram):
    pose = contact.physics.pose(ram)
    return replace(pose, movement=replace(pose.movement, x16=pose.movement.x16 - OFFSET * 16))


def timer(frame, pose):
    if pose.y != 164:
        return None
    clock = 341 if frame <= 5421 else 340
    for elapsed, after in enumerate(contact.physics.walk(pose.movement, count=90), 1):
        if after.x16 >= 3267 * 16:
            return frame + 48 + elapsed + clock + 33
    return None


def controls():
    physics = contact.physics
    assert physics.digest(COLUMNS) == "4309d466ed8784a2ca0293f1207937f4bf533fc9ac98ec90146a87bcc3a8b477"
    tiles = {int(row["world_column"]): bytes.fromhex(row["tiles_hex"])
             for row in physics.rows(COLUMNS) if row["visit"] == "7"}
    for column in range(221, 232):
        assert tiles[column] == bytes(physics.tile(column * 16 - OFFSET, y)
                                      for y in range(32, 240, 16))
    assert tiles[232][10] == 0x52
    starts, checked = {}, {}
    for name, (movie, movie_hash, trace, trace_hash, last) in CASES.items():
        assert physics.digest(movie) == movie_hash and physics.digest(trace) == trace_hash
        if name == "brick":
            report = json.loads((trace.parent / "validation.json").read_text())
            tools = json.loads((ROOT / "toolchain.json").read_text())
            assert report["status"] == "complete" and report["trace_sha256"] == trace_hash
            assert report["hashes"]["movie"] == movie_hash
            assert report["hashes"]["emulator"] == tools["fceux"]["binary_sha256"]
            assert report["hashes"]["rom"] == tools["baseline"]["rom_file_sha256"]
        values = {int(row["frame"]): bytes.fromhex(row["ram_hex"]) for row in physics.rows(trace)
                  if BRANCH <= int(row["frame"]) <= last}
        starts[name] = translate(values[BRANCH])
        for frame in range(BRANCH + 1, last + 1):
            before, current = values[frame - 1], values[frame]
            assert before[0x0E] == 8
            assert physics.step(translate(before), current[0x6FC]) == (translate(current), current[0x0E])
        checked[name] = last - BRANCH
        if name == "stock":
            assert timer(last, translate(values[last])) == 5923
    return starts, checked


def scan(start):
    physics = contact.physics
    frontier = {start: b""}
    advances, layers, leaders = 0, [], {}
    complete = True
    for frame in range(BRANCH + 1, LAST + 1):
        following = {}
        for pose, path in frontier.items():
            for pad in physics.choices(pose.movement.state == 0):
                if advances == MAX_TRANSITIONS or len(following) >= MAX_STATES:
                    complete = False
                    break
                after, engine = physics.step(pose, pad)
                advances += 1
                if engine == 5:
                    state = after.movement
                    due = timer(frame, after)
                    signature = (frame, after.y, state.moving, due)
                    entry = dict(frame=frame, y=after.y, x=state.x16 / 16 + OFFSET,
                                 moving=state.moving, projected_timer=due, pads=list(path + bytes([pad])))
                    if signature not in leaders or leaders[signature]["x"] < entry["x"]:
                        leaders[signature] = entry
                if engine == 8 and frame < LAST and contact.viable(after, LAST - frame):
                    following.setdefault(after, path + bytes([pad]))
            if not complete:
                break
        layers.append(dict(frame=frame, retained=len(following), advances=advances))
        if not complete:
            break
        frontier = following
    return dict(complete=complete, layers=layers, direct_contacts=list(leaders.values()))


def selection(arm):
    options = arm["direct_contacts"]
    key = lambda row: (not 165 <= row["y"] <= 167,
                       row["projected_timer"] if row["projected_timer"] is not None else 6999,
                       row["frame"], -row["x"])
    return sorted(options, key=key)[:4]


def config(movie, selected):
    scout = contact.scout
    rows = scout.movie_rows(movie)
    trials = [scout.trial("parent-repeat", {}, rows)]
    for index, option in enumerate(selected, 1):
        pads = {frame: contact.fm2_pad(pad) for frame, pad in enumerate(option["pads"], BRANCH + 1)}
        trials.append(scout.trial(f"model-{index:02d}", pads, rows))
    flag = scout.event("first-flag", BRANCH + 1, 5450,
                       {**SURFACE, "0x000e": {"min": 4, "max": 5}, "0x001d": 3})
    milestones = [flag, scout.event("castle", BRANCH + 1, 5650, {**SURFACE, "0x0746": 2}),
                  scout.event("timer", 5750, 6100, {**SURFACE, "0x0746": 4}),
                  scout.event("next", 6380, END, NEXT, kind="section")]
    definition = scout.config(BRANCH, END, trials, milestones)
    definition["trace_windows"] = [dict(start_frame=BRANCH, end_frame=LAST)]
    validate_config(definition, h.read_movie(movie)[3])
    return definition


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("check", "model", "replay"))
    args = parser.parse_args()
    contact.physics.motion = contact.motion
    starts, checked = controls()
    if args.stage == "check":
        for movie, *_ in CASES.values():
            config(movie, [])
        print(dict(checked=checked, stock_timer=5923))
        return
    OUT.mkdir(parents=True, exist_ok=True)
    report = OUT / "model.json"
    if args.stage == "model":
        arms = {name: scan(pose) for name, pose in starts.items()}
        report.write_text(json.dumps(dict(checked=checked, arms=arms), indent=2) + "\n")
        for name, arm in arms.items():
            print(name, arm["complete"], arm["layers"][-1], selection(arm))
        return
    arms = json.loads(report.read_text())["arms"]
    for name, (movie, *_) in CASES.items():
        path = OUT / f"{name}.json"
        path.write_text(json.dumps(config(movie, selection(arms[name])), indent=2) + "\n")
        subprocess.run([sys.executable, str(ROOT / "scripts/try_inputs_v2.py"), "--movie", str(movie),
                        "--config", str(path), "--out", str(OUT / f"{name}-001"), "--timeout", "180"],
                       cwd=ROOT, check=True)


if __name__ == "__main__":
    main()
