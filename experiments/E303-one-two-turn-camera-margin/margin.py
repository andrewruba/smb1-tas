#!/usr/bin/env python3
"""Measure optimistic camera and turn margins using the pinned E302 replay."""

import argparse
import csv
from hashlib import file_digest
import json
from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
MOVIE = ROOT / "experiments/E302-one-two-delayed-plant-crossing/candidates/delayed-middle-landing.fm2"
ARCHIVE = ROOT / "local/experiments/E302/pinned-delayed-middle-landing"
FIRST, TURN, DEADLINE = 3700, 3718, 3758
TICKS, CAP, WALK, SKID = 16, 40, 24, 11
CAMERA_GATE, MOUTH = 2816, 2860 * TICKS + 15
PIPE_EDGE, FAR_PIPE_FOOT = 2941 * TICKS - 1, 2964 * TICKS
GROUND_IN_GAP = 3717
SEPARATIONS = tuple(range(124, 131))
MAX_STATES, MAX_MOVES = 100_000, 8_000_000


def digest(path):
    with path.open("rb") as stream:
        return file_digest(stream, "sha256").hexdigest()


def pose(ram):
    assert ram[0x400] % TICKS == 0
    x = (256 * ram[0x6D] + ram[0x86]) * TICKS + ram[0x400] // TICKS
    speed = int.from_bytes(ram[0x57:0x58], signed=True)
    camera = 256 * ram[0x71A] + ram[0x71C]
    return x, speed, camera


def tile(ram, x, y):
    column = (x // TICKS) % 32
    base = 0x500 if column < 16 else 0x5D0
    return ram[base + column % 16 + y - 32]


def saved_frames():
    toolchain = json.loads((ROOT / "toolchain.json").read_text())
    report = json.loads((ARCHIVE / "validation.json").read_text())
    trace = ARCHIVE / "trace.csv"
    assert report["status"] == "complete" and report["trace_sha256"] == digest(trace)
    assert report["hashes"]["movie"] == digest(MOVIE)
    assert report["hashes"]["rom"] == toolchain["baseline"]["rom_file_sha256"]
    assert report["hashes"]["emulator"] == toolchain["fceux"]["binary_sha256"]
    with trace.open(newline="") as stream:
        frames = {int(row["frame"]): bytes.fromhex(row["ram_hex"]) for row in csv.DictReader(stream)
                  if FIRST <= int(row["frame"]) <= TURN}
    assert tuple(frames) == tuple(range(FIRST, TURN + 1))
    assert all(len(ram) == 2048 and ram[0x0E] == 8 for ram in frames.values())
    root = frames[FIRST]
    assert pose(root) == (46769, 40, 2793)
    assert (root[0xCE], root[0x1D], root[0x490], root[0x785], root[0x6D6]) == (128, 0, 255, 0, 1)
    terrain = {x: {y: tile(root, x, y) for y in (144, 160, 176, 192, 208)}
               for x in range(2896, 3009, 16)}
    assert tuple(terrain[x][160] for x in (2912, 2928, 2944, 2960, 2976, 2992)) == (16, 17, 0, 0, 16, 17)
    assert all(terrain[x][y] == 0 for x in (2944, 2960) for y in (144, 176, 192))
    assert all(terrain[x][208] for x in (2944, 2960))
    return frames, terrain, dict(report["hashes"], trace_sha256=report["trace_sha256"])


def possible_speeds(raw, supported):
    next_raw = set(range(max(-CAP, raw - 2), min(CAP, raw + 2) + 1))
    if supported and abs(raw) > WALK:
        clamp = WALK if raw > 0 else -WALK
        next_raw.update(range(clamp - 2, clamp + 3))
    if supported and abs(raw) < SKID:
        next_raw.update(range(-2, 3))
    return tuple(sorted(next_raw))


SPEEDS = {(raw, supported): possible_speeds(raw, supported)
          for raw in range(-CAP, CAP + 1) for supported in (False, True)}


def allows_ground(x, next_frame, free_support, gap_floor=GROUND_IN_GAP):
    return (free_support or x <= PIPE_EDGE or x >= FAR_PIPE_FOOT or
            (gap_floor is not None and next_frame >= gap_floor))


def match(frames):
    active_warp = None
    for frame, ram in frames.items():
        if frame == FIRST:
            continue
        previous = frames[frame - 1]
        x0, raw0, camera0 = pose(previous)
        x1, raw1, camera1 = pose(ram)
        assert x1 - x0 == raw1
        assert raw1 in SPEEDS[raw0, allows_ground(x0, frame, False)]
        if previous[0x6D6] != 4:
            assert camera1 - camera0 == max(0, x1 // TICKS - x0 // TICKS)
        if ram[0x6D6] == 4 and active_warp is None:
            active_warp = frame
    assert active_warp == 3716 and pose(frames[TURN]) == (47153, 4, 2816)
    return dict(matched_updates=TURN - FIRST, active_warp=active_warp,
                x_at_turn=pose(frames[TURN])[0] / TICKS, raw_at_turn=pose(frames[TURN])[1])


def westward_travel(raw, moves):
    west = max(0, -raw)
    return sum(max(TICKS, min(CAP, west + 2 * update)) for update in range(1, moves + 1))


def summarize(frontier, predecessors):
    ranked = sorted(frontier, key=lambda point: (point[0] - westward_travel(point[1], DEADLINE - TURN),
                                                  point[0], point[1], -frontier[point]))
    rows = []
    for separation in SEPARATIONS:
        gate = (CAMERA_GATE + separation) * TICKS
        final = next((point for point in ranked if frontier[point] >= gate), None)
        if final is None:
            rows.append(dict(separation=separation, gate=gate / TICKS, reached=False))
            continue
        ordered = [final]
        for previous in reversed(predecessors):
            ordered.append(previous[ordered[-1]])
        forward = list(reversed(ordered))
        hit = next(frame for frame, (x, _) in enumerate(forward, FIRST) if x >= gate)
        best_x = final[0] - westward_travel(final[1], DEADLINE - TURN)
        rows.append(dict(separation=separation, gate=gate / TICKS, reached=True, activation=hit,
                         peak_x=frontier[final] / TICKS, x_at_turn=final[0] / TICKS,
                         raw_at_turn=final[1], x_at_deadline=best_x / TICKS,
                         east_of_mouth=(best_x - MOUTH) / TICKS,
                         first_leg_raw=[speed for _, speed in forward[1:]]))
    return rows


def search(root, free_support, gap_floor=GROUND_IN_GAP):
    frontier = {root: root[0]}
    predecessors, count, max_width = [], 0, 1
    for frame in range(FIRST + 1, TURN + 1):
        following, source = {}, {}
        for (x, raw), peak in frontier.items():
            steps = SPEEDS[raw, allows_ground(x, frame, free_support, gap_floor)]
            count += len(steps)
            for speed in steps:
                moved = x + speed
                new_peak = max(moved, peak)
                point = (moved, speed)
                if new_peak > following.get(point, -1):
                    following[point] = new_peak
                    source[point] = (x, raw)
        max_width = max(max_width, len(following))
        if max_width > MAX_STATES or count > MAX_MOVES:
            return dict(complete=False, last_completed=frame - 1, truncated_on=frame,
                        maximum_states=max_width, modeled_moves=count)
        frontier = following
        predecessors.append(source)
    return dict(complete=True, maximum_states=max_width, modeled_moves=count,
                thresholds=summarize(frontier, predecessors))


def gap_fall(ram):
    x, _, _ = pose(ram)
    source = ROOT / "external/smb1-disassembly/src/prg.asm"
    listing = source.read_text().split("PlayerYSpdData:\n", 1)[1].splitlines()[0].split(";", 1)[0]
    dry_speeds = [int(value.strip().removeprefix("$"), 16) - 256
                  for value in listing.split(".db", 1)[1].split(",")[:5]]
    assert dry_speeds == [-4, -4, -4, -5, -5]
    head_columns = sorted({((point // TICKS) + 8) // 16 * 16
                           for point in range(x - 9 * CAP, x + 9 * CAP + 1)})
    min_head_row = (128 + 9 * min(dry_speeds) + 18) // 16 * 16
    assert min_head_row == 96
    assert all(tile(ram, column, y) == 0 for column in head_columns for y in range(min_head_row, 145, 16))
    jump = sum(max(dry_speeds) + update for update in range(9))
    assert jump == 0
    east = FIRST + (PIPE_EDGE + 1 - x + CAP - 1) // CAP
    west = FIRST + (x - 2900 * TICKS + 1 + CAP - 1) // CAP
    west_to_east = (PIPE_EDGE + 2 - 2900 * TICKS + CAP - 1) // CAP
    greatest_y = 128 + 5 * (TURN - 1 - east)
    assert east == 3708 and west + west_to_east > TURN and greatest_y == 173
    return dict(first_east_departure=east, first_west_departure=west,
                first_east_gap_after_west=west + west_to_east, jump_max_displacement_first_nine=jump,
                tested_head_columns=head_columns, first_head_row=min_head_row, max_y_on_3717=greatest_y,
                floor_ground_y=176, source_sha256=digest(source))


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("stage", choices=("check", "report"))
    stage = cli.parse_args().stage
    frames, terrain, hashes = saved_frames()
    control = match(frames)
    root = pose(frames[FIRST])[:2]
    if stage == "check":
        print(f"Matched {control['matched_updates']} movement and camera updates in pinned E302.")
        return
    assert ((PIPE_EDGE + 1 - root[0] + CAP - 1) // CAP) + FIRST == 3708
    late = westward_travel(0, DEADLINE - (TURN + 1))
    assert late == 1236
    result = dict(hashes=hashes, terrain=terrain, control=control,
                  late_mapping=dict(first_possible_frame=TURN + 1, max_pixels=late / TICKS,
                                    closest_x=(2940 * TICKS - late) / TICKS),
                  free_support=search(root, True), support_range=search(root, False),
                  gap_fall=gap_fall(frames[FIRST]), no_gap_floor=search(root, False, gap_floor=None))
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
