#!/usr/bin/env python3
"""Rank clean run-offs from the stock NES World 4-2 warp roof."""

import argparse
import csv
from itertools import groupby
import json
from pathlib import Path
import subprocess
import sys


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = ROOT / "local/experiments/E131"
CONTROL = ROOT / "local/experiments/E122/fceux-retimed-roof-001"
MOVIE = ROOT / "experiments/E122-four-two-facing-clip-exit/candidates/world-eight-7711.fm2"
MOVIE_SHA = "2410d4d8c12f2730db20185fd8515c009a3a54cf50688eaa1eb595ee221c5668"
sys.path.insert(0, str(ROOT / "experiments/E121-four-two-opening-acceleration"))
from opening import advance, digest, input_class, mask, position, ram_state  # noqa: E402

BRANCH, CAP, RELEASE_END, LAND_END = 7596, 7620, 7632, 7660
DEADLINE, MOUTH = 7710, 812 * 16 + 15
EDGE, LAST_X = 957 * 16, 964 * 16 - 1
MAX_STATES, MAX_TRANSITIONS, MAX_REPLAYS = 1_000_000, 40_000_000, 48
GROUND_MASKS = (0, 1, 2, 3, 64, 65, 66, 67)
GROUND_CHOICES = [(raw, input_class(raw, True, True)) for raw in GROUND_MASKS]
AIR_CHOICES = {raw: input_class(raw, False, False) for raw in range(4)}
AIR_POLICIES = [(2, 0), *((raw, count) for raw in (0, 1) for count in range(1, 4))]
AREA = {"0x075f": 3, "0x075c": 1, "0x0770": 1, "0x0772": 3,
        "0x074e": 1, "0x000e": 8, "0x06d6": 6}


def pose(ram):
    return (position(ram), ram_state(ram), ram[0x1D], ram[0xCE],
            ram[0x9F], ram[0x433], ram[0x416])


def terrain(ram):
    return {(x // 16, y // 16): ram[(0x500 if (x // 16) % 32 < 16 else 0x5D0)
                                    + (x // 16) % 16 + y - 32]
            for x in range(864, 1024, 16) for y in range(32, 192, 16)}


def air_step(current, controls, tiles):
    x, horizontal, _, y, speed, force, remainder = current
    horizontal = advance(horizontal, AIR_CHOICES[controls & 3])
    x += horizontal[0]
    whole, remainder = divmod(remainder + force, 256)
    y += speed + whole
    increment, force = divmod(force + 144, 256)
    speed += increment
    if speed >= 4 and force >= 128:
        speed, force = 4, 0
    if not 864 <= x // 16 < 1010 or y > 132:
        return None
    ix = x // 16
    foot_row = (y + 32) // 16
    side_row = (y + 24) // 16
    grounded = bool(tiles[((ix + 3) // 16, foot_row)] or tiles[((ix + 12) // 16, foot_row)])
    if grounded:
        if y % 16 >= 5:
            return None
        y &= 240
        speed, force = 0, 0
        side_row = (y + 24) // 16
    if tiles[((ix + 2) // 16, side_row)] or tiles[((ix + 13) // 16, side_row)]:
        return None
    return x, horizontal, 0 if grounded else 2, y, speed, force, remainder


def control():
    report = json.loads((CONTROL / "validation.json").read_text())
    trace = CONTROL / "trace.csv"
    toolchain = json.loads((ROOT / "toolchain.json").read_text())
    assert report["status"] == "complete"
    assert report["hashes"]["movie"] == digest(MOVIE) == MOVIE_SHA
    assert report["hashes"]["emulator"] == toolchain["fceux"]["binary_sha256"]
    assert report["hashes"]["rom"] == toolchain["baseline"]["rom_file_sha256"]
    assert report["trace_sha256"] == digest(trace)
    with trace.open(newline="") as stream:
        ram = {int(row["frame"]): bytes.fromhex(row["ram_hex"]) for row in csv.DictReader(stream)
               if BRANCH <= int(row["frame"]) <= LAND_END}
    assert all(a[0x490] == 255 and a[0x70A] == 144 and a[0xB5] == 1 for a in ram.values())
    assert all(a[0x723] == 1 and a[0x06D6] == 6 for a in ram.values())
    tiles = terrain(ram[CAP])
    current = pose(ram[BRANCH])
    for frame in range(BRANCH + 1, 7660):
        raw = ram[frame][0x06FC]
        if current[2] == 0:
            horizontal = advance(current[1], input_class(raw, True, True))
            x = current[0] + horizontal[0]
            current = x, horizontal, 2 if x >= EDGE else 0, *current[3:]
        else:
            current = air_step(current, raw, tiles)
        assert current == pose(ram[frame]), (frame, current, pose(ram[frame]))
    return ram, tiles, report["trace_sha256"]


def release_states(start):
    frontier = {(start[0], start[1]): b""}
    releases, history, transitions = {}, [], 0
    for frame in range(BRANCH + 1, RELEASE_END + 1):
        following = {}
        for (x, horizontal), path in frontier.items():
            for raw, args in GROUND_CHOICES:
                if frame <= CAP and raw not in (64, 65):
                    continue
                transitions += 1
                after = advance(horizontal, args)
                moved = x + after[0]
                if frame <= CAP and after[0] != 40:
                    continue
                if moved >= EDGE:
                    if moved <= LAST_X:
                        releases.setdefault((frame, moved, after), path + bytes((raw,)))
                    continue
                if moved + 40 * (RELEASE_END - frame) >= EDGE:
                    following.setdefault((moved, after), path + bytes((raw,)))
        assert len(following) <= MAX_STATES and transitions <= MAX_TRANSITIONS, (frame, len(following), transitions)
        frontier = following
        history.append(dict(frame=frame, grounded=len(frontier), releases=len(releases)))
    return releases, history, transitions


def optimistic_x(frame, x, raw):
    return x + sum(max(-40, raw - 2 * elapsed) for elapsed in range(1, DEADLINE - frame + 1))


def rank(releases, start, tiles):
    supports, policies = {}, 0
    for (release, x, horizontal), prefix in releases.items():
        for prepare, count in AIR_POLICIES:
            policies += 1
            current = x, horizontal, 2, *start[3:]
            path = bytearray(prefix)
            for frame in range(release + 1, LAND_END + 1):
                raw = prepare if frame <= release + count else 2
                current = air_step(current, raw, tiles)
                if current is None:
                    break
                path.append(raw)
                if current[2] == 0:
                    if current[3] == 128 and current[0] >= 916 * 16:
                        supports.setdefault((frame, current), (release, bytes(path)))
                    break
    ranked = []
    for (frame, current), (release, pads) in supports.items():
        x, horizontal, *_ = current
        speed, force = horizontal[:2]
        ranked.append((optimistic_x(frame, x, speed), frame, x, speed, force, release, pads))
    return sorted(ranked), policies


def leaders(ranked, ram):
    parent = bytes(a[0x06FC] for f, a in sorted(ram.items()) if f > BRANCH)
    distinct = {}
    for bound, frame, x, raw, force, release, pads in ranked:
        if pads == parent[:len(pads)]:
            continue
        distinct.setdefault((frame, x, raw, force), dict(
            bound_ticks=bound, frame=frame, x_ticks=x, raw_speed=raw, force=force,
            release=release, pads=list(pads)))
        if len(distinct) == MAX_REPLAYS:
            break
    return list(distinct.values())


def model():
    ram, tiles, trace_sha = control()
    initial = pose(ram[BRANCH])
    assert initial[2:] == (0, 32, 0, 0, 248)
    releases, history, transitions = release_states(initial)
    ranked, policies = rank(releases, initial, tiles)
    assert ranked
    return dict(control_trace_sha256=trace_sha, validated_updates=63, transitions=transitions,
                search=history, releases=len(releases), fall_policies=policies, supports=len(ranked),
                qualifying_supports=sum(row[0] <= MOUTH for row in ranked),
                leaders=leaders(ranked, ram))


def config(leads):
    entries = []
    for index, lead in enumerate(leads, 1):
        edits = []
        frame = BRANCH + 1
        for raw, group in groupby(lead["pads"]):
            length = sum(1 for _ in group)
            edits.append(dict(frame=frame, length=length, buttons=mask(raw)))
            frame += length
        entries.append(dict(id=f"drop{index:02d}", edits=edits))
    events = [("first-drop", CAP + 1, RELEASE_END, {**AREA, "0x001d": 2, "0x00ce": 32}),
              ("right-support", 7655, LAND_END, {**AREA, "0x001d": 0, "0x00ce": 128})]
    return dict(schema_version=2, branch_frame=BRANCH, end_frame=LAND_END, trials=entries,
                milestones=[dict(id=name, kind="diagnostic", start_frame=first, end_frame=last, when=when)
                            for name, first, last, when in events], references={}, continuations=[],
                trace_windows=[dict(start_frame=CAP, end_frame=LAND_END)],
                limits=dict(max_episodes=len(entries) + 1,
                            max_emulated_frames=BRANCH + (len(entries) + 2) * (LAND_END - BRANCH)))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--replay", action="store_true")
    args = parser.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    report_path = OUT / "drop-model.json"
    if not args.replay:
        result = model()
        with report_path.open("x") as stream:
            json.dump(result, stream, indent=2)
            stream.write("\n")
        print(json.dumps({k: v for k, v in result.items() if k != "leaders"}, indent=2))
        for row in result["leaders"][:6]:
            print({k: v for k, v in row.items() if k != "pads"})
        return
    result = json.loads(report_path.read_text())
    job_path = OUT / "drop.json"
    with job_path.open("x") as stream:
        json.dump(config(result["leaders"]), stream, indent=2)
        stream.write("\n")
    subprocess.run([sys.executable, "scripts/try_inputs_v2.py", "--movie", str(MOVIE),
                    "--config", str(job_path), "--out", str(OUT / "drop-001"), "--timeout", "180"],
                   cwd=ROOT, check=True)


if __name__ == "__main__":
    main()
