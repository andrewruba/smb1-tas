#!/usr/bin/env python3
"""Compare player inputs at the stock NES 1-1 flagpole from observed approaches."""

import argparse
from collections import defaultdict
from dataclasses import replace
from functools import lru_cache
import json
from pathlib import Path
import subprocess
import sys


ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "local/experiments/E167"
ARCHIVE = ROOT / "local/experiments/E164"
sys.path[:0] = [str(ROOT / "experiments" / name) for name in (
    "E127-one-one-flag-contact-model", "E164-one-one-early-stair-descent",
)]
import screen as physics
import scout

BRANCH, END = 1278, 1289
MAX_STATES, MAX_UPDATES = 1_000_000, 12_000_000
PINS = {
    "stock": "6a64be2d97bc894d1ee99710e5f2b9b39b859d8dfd8d60eff5f52b05b48d3dc8",
    "lead": "3e436214aad604053c34e5b51cddc8ede7938cf2cb32065a8ea1deaee0c18784",
}
MOVIE_FM2 = "RLDUTSBA"
ORIGINAL_MOTION = physics.motion


@lru_cache(maxsize=100_000)
def relative_motion(pose, pad):
    return ORIGINAL_MOTION(pose, pad)


def motion(pose, pad):
    moved = relative_motion(replace(pose, x16=0), pad)
    return replace(moved, x16=moved.x16 + pose.x16)


def route_path(parent, episode):
    return ARCHIVE / f"scout-{parent}-001" / "candidates" / f"{episode}.fm2"


def roots(parent):
    folder = ARCHIVE / f"scout-{parent}-001"
    path = folder / "milestones.csv"
    run = json.loads((folder / "run.json").read_text())
    assert run["status"] == "complete" and run["counters"]["control_replays"] == 1
    assert PINS[parent] == run["outputs_sha256"][path.name] == scout.digest(path)
    archive = list(physics.rows(path))
    early_top = {row["episode_id"] for row in archive if row["milestone_id"] == "early-top"}
    by_height = defaultdict(dict)
    for row in archive:
        episode = row["episode_id"]
        if row["milestone_id"] != "approach" or episode not in early_top or episode == "baseline":
            continue
        assert int(row["frame"]) == BRANCH
        ram = bytes.fromhex(row["ram_hex"])
        assert (ram[0x0E], ram[0x787], tuple(ram[0x7F8:0x7FB])) == (8, 10, (3, 7, 0))
        pose = physics.pose(ram)
        h = pose.movement
        if h.x16 >= 50328 and 145 <= pose.y <= 176 and h.speed >= 24 and pose.y_speed >= 0:
            by_height[pose.y].setdefault(pose, episode)
    selected = {}
    for y, poses in sorted(by_height.items()):
        ranked = sorted(poses.items(), key=lambda pair: (-pair[0].movement.x16, pair[1]))
        for pose, episode in ranked[:2]:
            movie = route_path(parent, episode)
            checksum = run["candidate_sha256"][movie.name]
            assert scout.digest(movie) == checksum
            selected[pose] = dict(parent=parent, episode=episode, sha256=checksum, height=y,
                                  x=pose.movement.x16 / 16, y_speed=pose.y_speed, speed=pose.movement.speed,
                                  force=pose.movement.force)
    assert len(selected) <= 12
    return selected


def validate_model():
    runtime = json.loads((ROOT / "toolchain.json").read_text())
    checked = {}
    for name in ("early-floor", "best-contact"):
        folder = ARCHIVE / f"fceux-{name}-001"
        trace = folder / "trace.csv"
        run = json.loads((folder / "validation.json").read_text())
        assert run["status"] == "complete" and run["trace_sha256"] == scout.digest(trace)
        assert run["hashes"]["emulator"] == runtime["fceux"]["binary_sha256"]
        assert run["hashes"]["rom"] == runtime["baseline"]["rom_file_sha256"]
        frames = {int(row["frame"]): bytes.fromhex(row["ram_hex"]) for row in physics.rows(trace)
                  if BRANCH <= int(row["frame"]) <= END}
        checked[name] = 0
        for frame in range(BRANCH + 1, END + 1):
            before, after = frames[frame - 1], frames[frame]
            if before[0x0E] != 8:
                break
            modeled = physics.step(physics.pose(before), after[0x6FC])
            assert modeled == (physics.pose(after), after[0x0E]), (name, frame, modeled)
            checked[name] += 1
    return checked


def projected_timer(frame, pose):
    if pose.y != 164:
        return None
    h = pose.movement
    clock = 370 if frame <= 1288 else 369
    for elapsed, after in enumerate(physics.walk(h, count=82), 1):
        if after.x16 >= 3267 * 16:
            return frame + 48 + elapsed + clock + 33
    return None


@lru_cache(maxsize=100_000)
def vertical_can_grab(state, y, speed, force, fraction, gravity, fall, origin, previous_a, remaining):
    """Grant every local terrain response independent of X."""
    if remaining == 0:
        return False
    for pressing in (False, True):
        if state == 0:
            if not pressing or previous_a:
                for stay in (0, 2):
                    if vertical_can_grab(stay, y, speed, force, fraction, gravity, fall, origin,
                                         pressing, remaining - 1):
                        return True
                continue
            starts = tuple((launch_speed, 0, 0, rise, drop, y, 1)
                           for launch_speed, rise, drop in (physics.jump_profile(cache) for cache in (0, 16, 25)))
        else:
            starts = ((speed, force, fraction, gravity, fall, origin, state),)
        for v0, f0, s0, rise, drop, y0, airborne in starts:
            use_fall = airborne == 2 or v0 >= 0 or (not (pressing and previous_a) and ((y0 - y) & 255) >= 1)
            applied_gravity = drop if use_fall else rise
            y1, v1, f1, s1 = physics.move_y(y, v0, f0, s0, applied_gravity)
            if 162 <= y1 <= 167 and v1 < 0:
                return True
            for vertical_speed in (v1, 1) if v1 < 0 and y1 % 16 >= 4 else (v1,):
                if vertical_can_grab(airborne, y1, vertical_speed, f1, s1, applied_gravity, drop, y0,
                                     pressing, remaining - 1):
                    return True
                if vertical_speed >= 0 and (160 <= y1 <= 164 or 176 <= y1 <= 180):
                    if vertical_can_grab(0, y1 & 240, 0, 0, s1, applied_gravity, drop, y0,
                                         pressing, remaining - 1):
                        return True
    return False


def viable(pose, remaining):
    h = pose.movement
    travel = sum(max(16, min(40, h.speed + 2 * step)) for step in range(1, remaining + 1))
    return h.x16 + travel >= 3158 * 16 and vertical_can_grab(
        h.state, pose.y, pose.y_speed, pose.y_force, pose.y_fraction, pose.gravity,
        pose.fall_force, pose.origin_y, pose.previous_a, remaining,
    )


def check_cut():
    folder = ARCHIVE / "fceux-best-contact-001"
    for row in physics.rows(folder / "trace.csv"):
        frame = int(row["frame"])
        if BRANCH <= frame < 1288:
            assert viable(physics.pose(bytes.fromhex(row["ram_hex"])), 1288 - frame), frame


def scan(initial, vertical_bound):
    frontier = {pose: (witness, b"") for pose, witness in initial.items()}
    layers, leaders, advances = [], {}, 0
    complete = True
    for frame in range(BRANCH + 1, END + 1):
        following = {}
        remaining = END - frame
        contacts = 0
        for pose, (root, masks) in frontier.items():
            for pad in physics.choices(pose.movement.state == 0):
                if advances == MAX_UPDATES or len(following) >= MAX_STATES:
                    complete = False
                    break
                after, engine = physics.step(pose, pad)
                advances += 1
                h = after.movement
                if engine == 5:
                    contacts += 1
                    key = (frame, after.y, h.moving, h.running, h.cache)
                    old = leaders.get(key)
                    if old is None or h.x16 > round(old["x"] * 16):
                        lead = physics.summarize(frame, after, root, masks + bytes((pad,)))
                        lead["projected_timer_start"] = projected_timer(frame, after)
                        leaders[key] = lead
                elif engine == 8 and remaining and h.x16 + 40 * remaining >= 3158 * 16:
                    if vertical_bound and not viable(after, remaining):
                        continue
                    if not vertical_bound and remaining <= 2 and not physics.can_rise(
                        h.state, after.y, after.y_speed, after.y_force, after.y_fraction,
                        after.gravity, after.fall_force, after.origin_y, after.previous_a,
                        physics.jump_profile(h.cache), remaining,
                    ):
                        continue
                    following.setdefault(after, (root, masks + bytes((pad,))))
            if not complete:
                break
        layers.append(dict(frame=frame, states=len(following), contacts=contacts, advances=advances))
        if not complete:
            break
        frontier = following
    return dict(complete=complete, starts=list(initial.values()), layers=layers, results=list(leaders.values()))


def fm2_pad(pad):
    return "".join(button if pad & (1 << bit) else "." for bit, button in enumerate(MOVIE_FM2))


def selected(report):
    results = [lead for arm in report["arms"].values() for lead in arm["results"]]
    key = lambda lead: (
        lead["projected_timer_start"] if lead["projected_timer_start"] is not None else 0,
        -lead["projected_castle_x"], lead["frame"], lead["root"]["episode"],
    )
    ranked = sorted(results, key=key)
    distinct = {}
    for lead in ranked:
        signature = (lead["frame"], lead["y"], lead["moving"], lead["projected_timer_start"])
        qualifies = (lead["frame"] < 1288 or lead["y"] != 164 or
                     lead["projected_timer_start"] is not None and lead["projected_timer_start"] <= 1816)
        if qualifies:
            distinct.setdefault(signature, lead)
    if ranked and not distinct:
        return ranked[:1]
    return list(distinct.values())[:6]


def replay_config(stock_rows, selections):
    comparisons = [scout.trial("stock-repeat", {}, stock_rows)]
    for index, lead in enumerate(selections, 1):
        root = lead["root"]
        movie = route_path(root["parent"], root["episode"])
        assert scout.digest(movie) == root["sha256"]
        rows = scout.movie_rows(movie)
        assert rows[:scout.TIMING_BRANCH] == stock_rows[:scout.TIMING_BRANCH]
        assert len(rows) == len(stock_rows)
        assert all((a[0], a[2]) == (b[0], b[2]) for a, b in zip(rows, stock_rows))
        assert rows[END:scout.TIMING_END] == stock_rows[END:scout.TIMING_END]
        pads = {frame: rows[frame - 1][1] for frame in range(scout.TIMING_BRANCH + 1, END + 1)}
        pads.update({frame: fm2_pad(pad) for frame, pad in enumerate(lead["pads"], BRANCH + 1)})
        comparisons.append(scout.trial(f"model-{index:02d}", pads, stock_rows))
    milestones = scout.timing(stock_rows, [])["milestones"]
    milestones.append(scout.event("direct-flag", BRANCH + 1, END, scout.FLAG))
    return scout.config(scout.TIMING_BRANCH, scout.TIMING_END, comparisons, milestones)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("check", "model", "replay"))
    parser.add_argument("--vertical-bound", action="store_true")
    args = parser.parse_args()
    physics.motion = motion
    stock, checksum = scout.PARENTS["stock"]
    assert scout.digest(stock) == checksum
    model_name = "model-vertical.json" if args.vertical_bound else "model.json"
    if args.stage == "check":
        sys.path.insert(0, str(ROOT / "scripts"))
        from try_inputs_v2 import h, validate_config

        assert [fm2_pad(pad) for pad in (0, 131, 64, 12)] == ["........", "RL.....A", "......B.", "..DU...."]
        print(dict(roots={parent: len(roots(parent)) for parent in PINS}, validated=validate_model()))
        if args.vertical_bound:
            check_cut()
        validate_config(replay_config(scout.movie_rows(stock), []), h.read_movie(stock)[3])
    elif args.stage == "model":
        OUT.mkdir(parents=True, exist_ok=True)
        checked = validate_model()
        arms = {}
        for parent in PINS:
            arm = scan(roots(parent), args.vertical_bound)
            arms[parent] = arm
            print(parent, "layers", arm["layers"], "complete", arm["complete"], flush=True)
        path = OUT / model_name
        with path.open("x") as stream:
            json.dump(dict(validated_updates=checked, arms=arms), stream, indent=2)
            stream.write("\n")
    elif args.stage == "replay":
        model = json.loads((OUT / model_name).read_text())
        selections = selected(model)
        if not selections:
            print("The model produced no direct contact for controller playback.")
            return
        job = replay_config(scout.movie_rows(stock), selections)
        path = OUT / "replay.json"
        with path.open("x") as stream:
            json.dump(job, stream, indent=2)
            stream.write("\n")
        subprocess.run([sys.executable, str(ROOT / "scripts/try_inputs_v2.py"),
                        "--movie", str(stock), "--config", str(path), "--out", str(OUT / "replay-001"),
                        "--timeout", "180"], cwd=ROOT, check=True)


if __name__ == "__main__":
    main()
