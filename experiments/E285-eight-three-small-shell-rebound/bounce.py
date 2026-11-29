#!/usr/bin/env python3
"""Check conditional Small Mario movement after a low Koopa stomp."""

import argparse
from collections import Counter
from functools import lru_cache
from itertools import product
import json
from math import ceil
from pathlib import Path
import sys


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
LOCAL = ROOT / "local/experiments"
E282 = LOCAL / "E282/fceux-early-west-kick-001/trace.csv"
E284 = LOCAL / "E284/fceux-visible-deep-001"
DONOR = LOCAL / "E065/official-001/trace.csv"
PINS = ROOT / "experiments/E283-eight-three-underfloor-donor/evidence.json"
MIN_X, MAX_X, INSIDE = 2053 * 16, 2059 * 16, 2078 * 16
MAX_STEPS = 2_000_000
RIGHT, LEFT, NEUTRAL, BOTH = 1, 2, 0, 3
HEIGHTS = (197, 198, 199, 200, 204)
SPEEDS = (24, 32, 36, 40)

sys.path.insert(0, str(ROOT / "experiments/E155-eight-four-wall-contact-model"))
import screen as motion  # noqa: E402


def observations(path, start, end):
    rows = {int(row["frame"]): bytes.fromhex(row["ram_hex"]) for row in motion.rows(path)
            if start <= int(row["frame"]) <= end}
    assert list(rows) == list(range(start, end + 1))
    return rows


def references():
    archived = json.loads(PINS.read_text())["pins"]
    for path in (DONOR, E282):
        assert motion.horizontal.digest(path) == archived[str(path.relative_to(ROOT))]
    geometry = motion.GEOMETRY / "columns.csv"
    report = json.loads((motion.GEOMETRY / "validation.json").read_text())
    assert motion.horizontal.digest(geometry) == report["output_sha256"][geometry.name]
    tiles = {int(row["world_column"]): bytes.fromhex(row["tiles_hex"]) for row in motion.rows(geometry)
             if row["visit"] == "13" and 126 <= int(row["world_column"]) <= 132}
    assert set(tiles) == set(range(126, 133))
    assert all(tiles[x] == bytes(13) for x in (128, 129))
    assert all(tiles[x] == bytes(11) + bytes((0x54, 0x54)) for x in (130, 131, 132))
    motion.TILES = tiles
    donor = observations(DONOR, 28178, 28197)
    checked = 0
    for f in range(28179, 28198):
        before, after = donor[f - 1], donor[f]
        assert before[0x754] == after[0x754] == 0 and before[0x714] == after[0x714] == 0
        guess = motion.step(motion.observed(before), after[0x6FC])
        actual = motion.observed(after)
        assert guess == actual, (f, guess, actual)
        checked += 1
    shells = []
    for f, ram in observations(E282, 14036, 14041).items():
        assert (ram[0x10], ram[0x17], ram[0x1F], ram[0xB7]) == (1, 0, 196, 1)
        x = (256 * ram[0x6F] + ram[0x88]) * 16 + ram[0x402] // 16
        camera = 256 * ram[0x71A] + ram[0x71C]
        assert ram[0x3D9] == 4 and camera == 2075
        shells.append(dict(frame=f, x16=x, y=ram[0xD0], observed_camera=camera))
    return checked, shells


def advance_y(y, vy, force, fraction):
    carry, fraction = divmod(fraction + force, 256)
    y += vy + carry
    carry, force = divmod(force + 144, 256)
    vy += carry
    if vy >= 4 and force >= 128:
        vy, force = 4, 0
    return y, vy, force, fraction


def sample_trajectories(start):
    profiles = {}
    for force, fraction in product((0, 112), range(256)):
        cur = (start, -4, force, fraction)
        seq = []
        for _ in range(24):
            cur = advance_y(*cur)
            y, vy, *_ = cur
            seq.append((y, vy >= 0))
            if vy >= 0 and y >= 192:
                break
        assert seq[-1][0] <= 196 and seq[-1][1]
        profiles.setdefault(tuple(seq), (force, fraction))
    return profiles


def describe(age, p):
    return dict(age=age, x=p.x / 16, y=p.y, raw_speed=p.motion[0], x_force=p.motion[1], cache=p.motion[2],
                facing=p.motion[3], moving=p.motion[4], vy=p.vy, y_velocity_fraction=p.force,
                y_fraction=p.fraction, gravity=p.fall, side_bits=p.sides)


def in_overlap(x, y, actor):
    return abs(x // 16 - actor["x16"] // 16) <= 11 and actor["y"] - 23 <= y <= actor["y"] + 1


def replay(root, advance):
    if root.x + 24 * 40 < INSIDE:
        return None
    p = root
    path = []
    reset = flipped = False
    for age in range(1, 25):
        sampled_y, sampled_speed, *_ = advance_y(p.y, p.vy, p.force, p.fraction)
        lower_landing = 192 <= sampled_y <= 196 and sampled_speed >= 0
        if lower_landing:
            for last in (RIGHT, BOTH):
                q = advance(p, last)
                if (q.state, q.y) != (0, 192) or q.x < INSIDE or q.sides & 2:
                    continue
                after = advance(q, RIGHT)
                tail = advance(after, RIGHT)
                if all(k.state == 0 and k.y == 192 and k.motion[0] > 0 for k in (after, tail)):
                    return [*path, (last, q), (RIGHT, after), (RIGHT, tail)]
            return None
        pad = NEUTRAL if flipped else LEFT if reset else RIGHT
        q = advance(p, pad)
        if q.state == 0:
            return None
        if pad == LEFT:
            flipped = True
        if 181 <= q.y <= 191 and q.vy >= 0 and p.motion[0] > 0 and q.motion[0] == 0:
            uncorrected = p.x + motion.horizontal_move(
                p.motion, motion.horizontal.input_class(pad, False, False), p.sides)[0]
            if uncorrected >= 2068 * 16 and q.x == uncorrected - 16:
                reset = True
        if q.x < 2048 * 16:
            return None
        path.append((pad, q))
        p = q
    return None


def evaluate(shells, use_cache, speeds=SPEEDS):
    by_height = {height: sample_trajectories(height) for height in HEIGHTS}
    numbers = Counter()
    selected = {}

    def new_step(p, pad):
        if numbers["advance"] >= MAX_STEPS:
            raise StopIteration
        numbers["advance"] += 1
        return motion.step(p, pad)

    advance = lru_cache(maxsize=262_144)(new_step) if use_cache else new_step
    complete = True
    stopped_at = None
    try:
        for speed, height, x in product(speeds, HEIGHTS, range(MIN_X, MAX_X)):
            compatible = [a for a in shells if in_overlap(x, height, a)]
            if not compatible:
                continue
            for (seq, (force, fraction)), facing, x_force in product(
                    by_height[height].items(), (1, 2), (0, 64, 128, 192)):
                if seq[-1][0] < 192 or x + len(seq) * 40 < INSIDE:
                    continue
                p = motion.Pose(x, height, (speed, x_force, speed, facing, 1, True, 0),
                                2, -4, force, fraction, 144, 144, False, 3)
                stopped_at = describe(0, p)
                numbers["compared"] += 1
                path = replay(p, advance)
                if path is None:
                    continue
                numbers["interior"] += 1
                age = len(path) - 2
                proof = dict(root=describe(0, p), eligible_shell_frames=[a["frame"] for a in compatible],
                             pads=[("N", "R", "L", "LR")[pad] for pad, _ in path],
                             support=describe(age, path[age - 1][1]),
                             retained=describe(len(path), path[-1][1]))
                old = selected.get(height)
                rank = (speed, age, -proof["support"]["x"])
                if old is None or rank < old[0]:
                    selected[height] = rank, proof
    except StopIteration:
        complete = False
    return dict(complete=complete, cache_enabled=use_cache, counters=dict(numbers),
                first_incomplete_root=None if complete else stopped_at,
                cache_hits=advance.cache_info().hits if use_cache else 0,
                trajectory_counts={y: len(profiles) for y, profiles in by_height.items()},
                selected={y: result for y, (_, result) in selected.items()})


def compare_visible_window(proof):
    recorded = json.loads((E284 / "validation.json").read_text())
    toolchain = json.loads((ROOT / "toolchain.json").read_text())
    trace = E284 / "trace.csv"
    witness = ROOT / "experiments/E284-eight-three-camera-safe-shell/candidates/visible-deep-shell.fm2"
    assert recorded["status"] == "complete" and recorded["trace_sha256"] == motion.horizontal.digest(trace)
    assert recorded["hashes"]["movie"] == motion.horizontal.digest(witness)
    assert recorded["hashes"]["rom"] == toolchain["baseline"]["rom_file_sha256"]
    assert recorded["hashes"]["emulator"] == toolchain["fceux"]["binary_sha256"]
    data = observations(trace, 14014, 14058)
    kick_frame = 14014
    assert data[kick_frame][0x1F] == 132
    kick = motion.observed(data[kick_frame])
    root = proof["root"]
    matches = []
    for f in range(14051, 14059):
        prev, ram = data[f - 1], data[f]
        assert ram[0x10] and ram[0x17] == 0 and ram[0x1F] == 196
        if ram[0x3D9] or ram[9] & 1:
            continue
        camera = 256 * ram[0x71A] + ram[0x71C]
        if root["x"] < camera:
            continue
        actor = list(ram[0x4B4:0x4B8])
        position = int(root["x"]) - camera
        player = (position + 3, root["y"] + 20, position + 13, root["y"] + 32)
        if not (player[0] <= actor[2] and actor[0] <= player[2]
                and player[1] <= actor[3] and actor[1] <= player[3]):
            continue
        seen = motion.observed(ram)
        distance = seen.x / 16 - root["x"]
        minimum_ordinary_x = (kick.x - 40 * (f - kick_frame)) / 16
        matches.append(dict(frame=f, camera=camera, frame_counter=ram[9], shell_box=actor,
                            prior_shell_y=prev[0xD0], conditional_player_box=player,
                            observed_player=describe(0, seen), east_of_needed_x=distance,
                            fullspeed_updates_to_cover_distance=ceil(distance / 2.5),
                            minimum_x_from_recorded_kick_at_cap=minimum_ordinary_x,
                            short_of_examined_root_domain=minimum_ordinary_x - (MAX_X - 1) / 16))
    return dict(trace_sha256=recorded["trace_sha256"], witness_sha256=recorded["hashes"]["movie"],
                observed_kick=describe(kick_frame, kick), conditional_start=root,
                matching_visible_collision_updates=matches)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--uncached", action="store_true")
    mode.add_argument("--partitions", action="store_true")
    args = parser.parse_args()
    checked, shells = references()
    report = dict(donor_matched_updates=checked, shell_samples=shells)
    if args.partitions:
        reports = {speed: evaluate(shells, True, (speed,)) for speed in SPEEDS}
        leaders = next(arm["selected"] for arm in reports.values() if 197 in arm["selected"])
        report.update(partitions=reports, visible_comparison=compare_visible_window(leaders[197]))
    else:
        report["modeled"] = evaluate(shells, not args.uncached)
    print(json.dumps(report, indent=2))
