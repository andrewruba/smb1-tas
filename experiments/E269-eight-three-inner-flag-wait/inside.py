#!/usr/bin/env python3
"""Retain verified 8-3 base footings through a no-fireworks clock tick."""

import argparse
from dataclasses import replace
from functools import cache
import json
from pathlib import Path
import subprocess
import sys


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
LOCAL = ROOT / "local/experiments"
OUT = LOCAL / "E269"
SOURCE = ROOT / "experiments/E028-transition-discovery/candidates"
TERRAIN = LOCAL / "E025/fresh-r000-001/columns.csv"
sys.path.insert(0, str(ROOT / "experiments/E167-one-one-early-stair-input-screen"))
import screen_contact as contact  # noqa: E402


physics = contact.physics
physics.motion = contact.motion
BRANCH, FIRST_JUMP, LAST, END = 14492, 14511, 14538, 15500
OFFSET = 256
STATE_CAP, ADVANCE_CAP = 350_000, 12_000_000
INNER = range((3411 - OFFSET) * 16, (3419 - OFFSET) * 16)
CASES = {
    "clip": ("base-clip-243", "clip243",
             "ee8da9169bf94abba6c5ba72347c0f165842ade551b11d956438895ccf9bd3c5",
             "cfe78f66fedde396ead114d72bbf70c196f52a7d0a9a95f61c0b7d4577419466"),
    "deep": ("deep-contact", "deep",
             "c592e8017e230f56729c2c283f106622aae664965230402cc6096ef1720e52d1",
             "a660322ab5d6c3b88c99389c2743534361d5d548919e828aaa8ab2ef63031e55"),
}
TOOLCHAIN = json.loads((ROOT / "toolchain.json").read_text())
FLOOR_VERTICAL = dict(y_speed=0, y_force=0, y_fraction=0, gravity=0, fall_force=0, origin_y=176)
GROUND = physics.choices(True)
WAIT = tuple(mask for mask in GROUND if not mask & 128)
JUMP = tuple(mask for mask in GROUND if mask & 128)
AIR = physics.choices(False)
SURFACE = {"0x075f": 7, "0x075c": 2, "0x0770": 1, "0x0772": 3,
           "0x074e": 1, "0x0750": 33, "0x0751": 8}
NEXT_AREA = {**SURFACE, "0x075c": 3, "0x074e": 3, "0x0750": 101, "0x000e": 8}


def translate(ram):
    p = physics.pose(ram)
    return replace(p, movement=replace(p.movement, x16=p.movement.x16 - OFFSET * 16))


def on_floor(pose):
    return pose.y == 176 and pose.movement.state == 0


def canonical(pose):
    return replace(pose, **FLOOR_VERTICAL) if on_floor(pose) else pose


@cache
def wait_step(pose, pad):
    after, engine = physics.step(pose, pad)
    return canonical(after), engine


def read_ram(trace):
    return {int(row["frame"]): bytes.fromhex(row["ram_hex"]) for row in physics.rows(trace)}


def control(name):
    assert physics.digest(TERRAIN) == "4309d466ed8784a2ca0293f1207937f4bf533fc9ac98ec90146a87bcc3a8b477"
    columns = {int(row["world_column"]): bytes.fromhex(row["tiles_hex"])
               for row in physics.rows(TERRAIN) if row["visit"] == "13"}
    for column in range(211, 219):
        assert columns[column] == bytes(physics.tile(column * 16 - OFFSET, y) for y in range(32, 240, 16))
    stem, archive, movie_hash, trace_hash = CASES[name]
    movie = SOURCE / f"{stem}.fm2"
    folder = LOCAL / f"E028/verify-{archive}-001"
    validation = json.loads((folder / "validation.json").read_text())
    trace = folder / "trace.csv"
    assert validation["status"] == "complete" and validation["original_start"]
    assert validation["hashes"]["movie"] == physics.digest(movie) == movie_hash
    assert validation["output_sha256"]["trace.csv"] == physics.digest(trace) == trace_hash
    assert validation["hashes"]["rom"] == TOOLCHAIN["baseline"]["rom_file_sha256"]
    assert validation["hashes"]["runner"] == TOOLCHAIN["fceux"]["binary_sha256"]
    ram = read_ram(trace)
    checked = 0
    for frame in range(14489, 14499):
        if ram[frame - 1][0x0E] != 8:
            break
        after, engine = physics.step(translate(ram[frame - 1]), ram[frame][0x6FC])
        assert engine == ram[frame][0x0E], (frame, engine, ram[frame][0x0E])
        assert after == translate(ram[frame]), (frame, after, translate(ram[frame]))
        checked += 1
    branch = translate(ram[BRANCH])
    assert on_floor(branch) and branch.movement.x16 in INNER and not branch.previous_a
    for pad in GROUND:
        after, engine = physics.step(branch, pad)
        normalized, result = wait_step(canonical(branch), pad)
        assert (canonical(after), engine) == (normalized, result)
    return movie, canonical(branch), dict(movie_sha256=movie_hash, trace_sha256=trace_hash,
                                          source_updates=checked, normalized_checks=len(GROUND))


def clock_at(frame):
    # Player control runs before the tick, and a flag grab suppresses it.
    return 243 if frame <= 14514 else 242


def describe(frame, pose, path):
    h = pose.movement
    return dict(frame=frame, x=OFFSET + h.x16 / 16, y=pose.y, y_speed=pose.y_speed,
                speed=h.speed, cache=h.cache, moving=h.moving, running=h.running,
                clock=clock_at(frame), pads=[contact.fm2_pad(pad) for pad in path])


def scan(branch):
    waits, airborne = {branch: b""}, {}
    leaders, layers = {}, []
    advances, complete = 0, True
    for frame in range(BRANCH + 1, LAST + 1):
        next_waits, next_airborne = {}, {}
        paths = [(p, path, 0, WAIT if frame < FIRST_JUMP else GROUND) for p, path in waits.items()]
        paths.extend((p, path, age, AIR) for (p, age), path in airborne.items())
        for pose, path, age, pads in paths:
            for pad in pads:
                if advances == ADVANCE_CAP or len(next_waits) + len(next_airborne) >= STATE_CAP:
                    complete = False
                    break
                advances += 1
                launch = age == 0 and pad & 128
                if age or launch:
                    after, engine = physics.step(pose, pad)
                else:
                    after, engine = wait_step(pose, pad)
                h = after.movement
                if engine == 5 and 162 <= after.y <= 167:
                    signature = frame, after.y, h.moving, h.cache, h.running, h.x16 % 16
                    if signature not in leaders:
                        leaders[signature] = describe(frame, after, path + bytes([pad]))
                if engine != 8 or frame == LAST:
                    continue
                if not (age or launch) and on_floor(after) and h.x16 in INNER:
                    if after not in next_waits:
                        next_waits[after] = path + bytes([pad])
                if (age or launch) and age < 3 and after.y >= 162 and h.state == 1:
                    key = after, age + 1
                    if key not in next_airborne:
                        next_airborne[key] = path + bytes([pad])
            if not complete:
                break
        layers.append(dict(frame=frame, waits=len(next_waits), airborne=len(next_airborne),
                           max_wait_cache=max((p.movement.cache for p in next_waits), default=None),
                           advances=advances))
        if not complete or not (next_waits or next_airborne):
            break
        waits, airborne = next_waits, next_airborne
    return dict(complete=complete, layers=layers, contacts=list(leaders.values()))


def pick(result):
    def priority(h):
        return (not (165 <= h["y"] <= 167 and h["moving"] == 1 and h["y_speed"] < 0),
                h["clock"] != 242, h["frame"], h["moving"] != 1, -h["x"], -h["cache"])

    groups = {}
    for entry in sorted(result["contacts"], key=priority):
        key = entry["clock"], entry["y"], entry["moving"]
        groups.setdefault(key, entry)
    return list(groups.values())[:4]


def config(movie, selected):
    scout = contact.scout
    rows = scout.movie_rows(movie)
    trials = []
    for index, entry in enumerate(selected, 1):
        pads = dict(enumerate(entry["pads"], BRANCH + 1))
        trials.append(scout.trial(f"model-{index}", pads, rows))
    milestones = [scout.event("direct", BRANCH + 1, LAST, {**SURFACE, "0x000e": 5, "0x001d": 3}),
                  scout.event("castle", BRANCH + 1, END, {**SURFACE, "0x0746": 2}),
                  scout.event("timer", BRANCH + 1, END, {**SURFACE, "0x0746": 4}),
                  scout.event("next", 15100, END, NEXT_AREA, kind="section")]
    result = scout.config(BRANCH, END, trials, milestones)
    result["trace_windows"] = [dict(start_frame=BRANCH, end_frame=LAST)]
    return result


def replay(name, movie, selected):
    definition = OUT / f"{name}-replay.json"
    definition.write_text(json.dumps(config(movie, selected), indent=2) + "\n")
    folder = OUT / f"{name}-replay"
    subprocess.run([sys.executable, "-B", str(ROOT / "scripts/try_inputs_v2.py"), "--movie", str(movie),
                    "--config", str(definition), "--out", str(folder), "--timeout", "120"],
                   cwd=ROOT, check=True, stdout=sys.stderr)


def replay_evidence(name, selected):
    folder = OUT / f"{name}-replay"
    trace = folder / "milestones.csv"
    run = json.loads((folder / "run.json").read_text())
    assert run["status"] == "complete" and run["counters"]["control_replays"] == 1
    assert run["outputs_sha256"][trace.name] == physics.digest(trace)
    episodes = {}
    for row in physics.rows(trace):
        trial, kind, frame = row["episode_id"], row["milestone_id"], int(row["frame"])
        if not trial.startswith("model-"):
            continue
        sample = bytes.fromhex(row["ram_hex"])
        event = dict(frame=frame, clock=int("".join(map(str, sample[0x7F8:0x7FB]))),
                     engine=sample[0x0E], x=sample[0x6D] * 256 + sample[0x86] + sample[0x400] / 256,
                     y=sample[0xCE], moving=sample[0x45], cache=sample[0x700],
                     fireworks=sample[0x6D7])
        episodes.setdefault(trial, {})[kind] = event
    result = []
    for index, prediction in enumerate(selected, 1):
        trial = f"model-{index}"
        actual = episodes[trial]
        assert all(actual["direct"][key] == prediction[key]
                   for key in ("frame", "clock", "x", "y", "moving", "cache")), (trial, actual, prediction)
        movie = folder / "candidates" / f"{trial}.fm2"
        assert run["candidate_sha256"][movie.name] == physics.digest(movie)
        result.append(dict(trial=trial, movie_sha256=physics.digest(movie), observations=actual))
    return dict(milestones_sha256=physics.digest(trace), results=result)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("name", choices=CASES)
    parser.add_argument("stage", choices=("check", "model", "replay", "report"))
    args = parser.parse_args()
    movie, start, checks = control(args.name)
    OUT.mkdir(parents=True, exist_ok=True)
    model = OUT / f"{args.name}-model.json"
    if args.stage == "check":
        print(json.dumps(checks, indent=2))
    elif args.stage == "model":
        result = scan(start)
        model.write_text(json.dumps(result, indent=2) + "\n")
        print(json.dumps(dict(complete=result["complete"], last=result["layers"][-1],
                              contact_classes=len(result["contacts"]), selected=pick(result)), indent=2))
    else:
        result = json.loads(model.read_text())
        selected = pick(result)
        if args.stage == "replay":
            if selected:
                replay(args.name, movie, selected)
        else:
            observed = replay_evidence(args.name, selected) if selected else None
            print(json.dumps(dict(case=args.name, checks=checks, model_sha256=physics.digest(model),
                                  complete=result["complete"], layers=result["layers"],
                                  contact_classes=len(result["contacts"]), selected=selected,
                                  replay=observed), indent=2))


if __name__ == "__main__":
    main()
