#!/usr/bin/env python3
"""Compare stock horizontal movement and camera holds at the second 4-2 strip."""

import argparse
from collections import defaultdict
from dataclasses import replace
import json
from pathlib import Path
import sys


ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "experiments/E214-four-two-held-camera-hop"))
import hold


LOCAL = ROOT / "local/experiments"
ARCHIVE = LOCAL / "E215/coast-001"
OUT = LOCAL / "E224"
START, LAST_SIDE, FLOOR, END, BRIDGE = 6940, 6948, 6959, 6963, 6982
AIR = (0, 1, 2, 3, 64, 65, 66, 67)
ARCHIVE_TRACE = "6c8ad7569d30073cd22acd50e9cc6cd6236cd04450595f4d1a0accfa4fa0e3bd"
ARCHIVE_MANIFEST = "a8b1a21791e6a2a776b5e90c27982deec9e69c61b0ab6f262a19b744ee049518"
PINNED = {
    "original": ("E130/fceux-earlier-thin-strip-001",
                 "E130-four-two-shelf-descent/candidates/earlier-thin-strip.fm2"),
    "coast": ("E215/fceux-coast-09-6946-002",
              "E215-four-two-shelf-coast-force/candidates/closest-changed-coast.fm2"),
}
HEIGHTS = (118, 118, 119, 120, 122, 124, 127, 130, 134, 138, 142, 146,
           150, 154, 158, 162, 166, 170, 174, 176, 176, 176, 176, 176)


def state(ram):
    assert (ram[0x0E], ram[0x723], ram[0x704], ram[0x754]) == (8, 0, 0, 1)
    return hold.contact.physics.extract(ram), hold.camera(ram), ram[0x785]


def check_terrain():
    image = LOCAL / "E025/fresh-r000-001/columns.csv"
    assert hold.digest(image) == "4309d466ed8784a2ca0293f1207937f4bf533fc9ac98ec90146a87bcc3a8b477"
    columns = {int(row["world_column"]): bytes.fromhex(row["tiles_hex"])
               for row in hold.rows(image) if row["visit"] == "9"}
    for column in (52, 53, 54, 55, 56):
        assert not any(columns[column][6:7] + columns[column][8:11])
        assert columns[column][11] == 0x54
    assert [columns[column][7] for column in range(52, 57)] == [0, 0, 0xC0, 0xC1, 0xC0]


def brick_at(x):
    return 864 <= x < 912


def stop(pose, timer, east):
    blocked = 253 if east else 254
    dx = 16 if east else -16
    pose = replace(pose, collision=blocked)
    if pose.speed * dx <= 0:
        return replace(pose, x16=pose.x16 + dx, speed=0), 16
    return pose, timer


def step(before, raw, frame):
    pose, camera, timer = hold.advance(before, raw, frame == FLOOR)
    x = pose.x16 // 16
    assert 832 <= x and x + 13 < 912, ("outside the measured flat corridor", frame, x)
    if frame <= LAST_SIDE:
        y = HEIGHTS[frame - START]
        if y < 128 and (brick_at(x + 3) or brick_at(x + 12)):
            assert y >= 117 and pose.moving in (1, 2)
            pose, timer = stop(pose, timer, pose.moving == 2)
        elif y >= 120:
            if brick_at(x + 2):
                pose, timer = stop(pose, timer, True)
            elif brick_at(x + 13):
                pose, timer = stop(pose, timer, False)
    return pose, camera, timer


def trace_check(rows):
    anchor = rows[START]
    assert (anchor[0xCE], anchor[0x9F], anchor[0x416], anchor[0x433], anchor[0x1D],
            anchor[0x490], anchor[0x785], anchor[0x57]) == (118, 0, 88, 24, 1, 254, 16, 0)
    assert hold.camera(anchor) == 745
    tested = 0
    for frame in range(START + 1, END + 1):
        before, after = rows[frame - 1], rows[frame]
        assert after[0xCE] == HEIGHTS[frame - START] and bool(after[0x1D]) == (frame < FLOOR)
        if after[0x785] == 0:
            break
        assert step(state(before), after[0x6FC], frame) == state(after), frame
        tested += 1
    return tested


def archived():
    check_terrain()
    manifest, trace = ARCHIVE / "run.json", ARCHIVE / "trace.csv"
    report = json.loads(manifest.read_text())
    assert report["status"] == "complete" and report["counters"]["control_replays"] == 1
    assert hold.digest(manifest) == ARCHIVE_MANIFEST
    assert hold.digest(trace) == report["outputs_sha256"][trace.name] == ARCHIVE_TRACE
    observations = defaultdict(dict)
    for row in hold.rows(trace):
        frame = int(row["frame"])
        if START <= frame <= END:
            observations[row["episode_id"]][frame] = bytes.fromhex(row["ram_hex"])
    assert len(observations) == 192
    roots, native = {}, 0
    for episode, rows in observations.items():
        native += trace_check(rows)
        candidate = ARCHIVE / "candidates" / f"{episode}.fm2"
        assert hold.digest(candidate) == report["candidate_sha256"][candidate.name]
        roots.setdefault(state(rows[START]), str(candidate.relative_to(ROOT)))

    toolchain = json.loads((ROOT / "toolchain.json").read_text())
    pinned = {}
    for label, (relative, movie) in PINNED.items():
        folder = LOCAL / relative
        trace = folder / "trace.csv"
        receipt = json.loads((folder / "validation.json").read_text())
        assert receipt["status"] == "complete" and receipt["trace_sha256"] == hold.digest(trace)
        assert receipt["hashes"]["movie"] == hold.digest(ROOT / "experiments" / movie)
        assert receipt["hashes"]["emulator"] == toolchain["fceux"]["binary_sha256"]
        assert receipt["hashes"]["rom"] == toolchain["baseline"]["rom_file_sha256"]
        rows = {int(row["frame"]): bytes.fromhex(row["ram_hex"]) for row in hold.rows(trace)
                if START <= int(row["frame"]) <= END}
        pinned[label] = trace_check(rows)
    return roots, dict(native_histories=len(observations), native_updates=native, pinned_updates=pinned)


def screen(starting):
    active = {(key, False): (movie, b"") for key, movie in starting.items()}
    ranked, counts, updates = [], [], 0
    for frame in range(START + 1, END + 1):
        following = {}
        for (before, hopped), (movie, path) in active.items():
            masks = AIR if before[0].state != 0 else hold.GROUND + tuple(raw | 128 for raw in AIR)
            for raw in masks:
                assert updates < 20_000_000
                after = step(before, raw, frame)
                updates += 1
                pose, camera, timer = after
                launch = hopped or bool(raw & 128)
                moves = path + bytes((raw,))
                if frame >= LAST_SIDE and pose.x16 + hold.optimistic(pose.speed, timer - 1) < 16 * (camera + 131):
                    continue
                if timer == 1:
                    offset = pose.x16 - 16 * camera
                    projection = pose.x16 + hold.optimistic(pose.speed, BRIDGE - frame)
                    ranked.append(dict(frame=frame, x=pose.x16 / 16, camera=camera,
                                       separation=offset / 16, projected=projection / 16, hopped=launch,
                                       parent=movie, masks=list(moves)))
                else:
                    following.setdefault((after, launch), (movie, moves))
        active = following
        counts.append(len(active))
        assert len(active) <= 160_000
    assert not active
    ranked.sort(key=lambda row: (row["separation"], row["projected"]), reverse=True)
    passing = [row for row in ranked if row["separation"] >= 132]
    return dict(transitions=updates, held_states=len(ranked), peak=max(counts), passes_hold=len(passing),
                passes_joint=sum(row["projected"] >= 911.625 for row in passing),
                best=ranked[0], best_hop=next((row for row in ranked if row["hopped"]), None),
                passing=passing[:12])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("check", "screen"))
    args = parser.parse_args()
    starting, checks = archived()
    result = dict(roots=len(starting), checks=checks)
    if args.stage == "screen":
        result["screen"] = screen(starting)
        OUT.mkdir(exist_ok=True)
        (OUT / "screen.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
