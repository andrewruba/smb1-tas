#!/usr/bin/env python3
"""Compare horizontal 4-2 movement while the first brick holds the camera."""

import argparse
from collections import defaultdict
from dataclasses import replace
import json
from pathlib import Path
import sys


ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "experiments/E214-four-two-held-camera-hop"))
import hold


ARCHIVE = ROOT / "local/experiments/E218"
OUT = ROOT / "local/experiments/E220"
START, FLOOR, END, BRIDGE = 6921, 6934, 6938, 6982
AIR = (0, 1, 2, 3, 64, 65, 66, 67)
ARCHIVES = {
    "hold": ("47c5e59d3c458af54a413cae6ee8a318aa344fbcf8edf4620282b707e162b8b7",
             "45fc61cca90ccee70841c32e8b0a6cd808fd6d416461830397feecbffae0ad74",
             "west-camera-coast"),
    "transfer": ("b12cfdb0d039fa70c5d96ed2990d9128f4b9918fea2378622f6291ceb6a646e7",
                 "961350ff430336359cc7a833310860585a96623b2405f3dfcc7371634dfb2d1b",
                 "running-transfer-coast"),
}


def state(ram):
    assert (ram[0x0E], ram[0x1D], ram[0x723], ram[0x704], ram[0x754]) in (
        (8, 0, 0, 0, 1), (8, 1, 0, 0, 1)
    )
    return hold.contact.physics.extract(ram), hold.camera(ram), ram[0x785]


def check_terrain():
    terrain = ROOT / "local/experiments/E025/fresh-r000-001/columns.csv"
    assert hold.digest(terrain) == "4309d466ed8784a2ca0293f1207937f4bf533fc9ac98ec90146a87bcc3a8b477"
    columns = {int(row["world_column"]): bytes.fromhex(row["tiles_hex"])
               for row in hold.rows(terrain) if row["visit"] == "9"}
    for column in (49, 52):
        assert not any(columns[column][3:8])
    for column in (50, 51):
        assert columns[column][3:8] == bytes((0xC0, 0, 0, 0, 0xC0))


def step(before, raw, frame):
    touch_floor = frame == FLOOR
    pose, camera, timer = hold.advance(before, raw, touch_floor)
    assert 784 <= pose.x16 // 16 < 834, ("outside terrain", frame, pose)
    if touch_floor:
        assert any(800 <= pose.x16 // 16 + point < 832 for point in (3, 12)), (
            "missed lower strip", frame, pose
        )
    if frame in (6922, 6923):
        x = pose.x16 // 16
        if 800 <= x + 2 < 832:
            pose = replace(pose, collision=253)
            if pose.speed <= 0:
                pose, timer = replace(pose, x16=pose.x16 + 16, speed=0), 16
        elif 800 <= x + 13 < 832:
            pose = replace(pose, collision=254)
            if pose.speed >= 0:
                pose, timer = replace(pose, x16=pose.x16 - 16, speed=0), 16
    elif pose.state == 0:
        assert any(800 <= pose.x16 // 16 + point < 832 for point in (3, 12))
    return pose, camera, timer


def check_rows(rows):
    first = rows[START]
    assert (first[0xCE], first[0x9F], first[0x416], first[0x433], first[0x490], first[0x785]) == (
        63, 3, 88, 120, 253, 16
    )
    assert first[0x6FC] & 128 == 0
    matched = 0
    for frame in range(START + 1, END + 1):
        after = rows[frame]
        if after[0x785] == 0:
            break
        assert step(state(rows[frame - 1]), after[0x6FC], frame) == state(after), frame
        matched += 1
    return matched


def roots():
    check_terrain()
    toolchain = json.loads((ROOT / "toolchain.json").read_text())
    all_roots, counts = {}, {}
    for name, (trace_hash, manifest_hash, movie_stem) in ARCHIVES.items():
        folder = ARCHIVE / f"{name}-001"
        raw, manifest = folder / "trace.csv", folder / "run.json"
        report = json.loads(manifest.read_text())
        assert report["status"] == "complete" and report["counters"]["control_replays"] == 1
        assert hold.digest(manifest) == manifest_hash
        assert hold.digest(raw) == report["outputs_sha256"][raw.name] == trace_hash
        observations = defaultdict(dict)
        for row in hold.rows(raw):
            frame = int(row["frame"])
            if START <= frame <= END:
                observations[row["episode_id"]][frame] = bytes.fromhex(row["ram_hex"])
        native_checks = 0
        for episode, saved in observations.items():
            native_checks += check_rows(saved)
            candidate = folder / "candidates" / f"{episode}.fm2"
            assert hold.digest(candidate) == report["candidate_sha256"][candidate.name]
            all_roots.setdefault(state(saved[START]), str(candidate.relative_to(ROOT)))
        fceux = ARCHIVE / f"fceux-{name}-001"
        path = fceux / "trace.csv"
        validation = json.loads((fceux / "validation.json").read_text())
        movie = ROOT / "experiments/E218-four-two-first-strip-coast/candidates" / f"{movie_stem}.fm2"
        assert validation["status"] == "complete" and validation["trace_sha256"] == hold.digest(path)
        assert validation["hashes"]["movie"] == hold.digest(movie)
        assert validation["hashes"]["emulator"] == toolchain["fceux"]["binary_sha256"]
        assert validation["hashes"]["rom"] == toolchain["baseline"]["rom_file_sha256"]
        saved = {int(row["frame"]): bytes.fromhex(row["ram_hex"]) for row in hold.rows(path)
                 if START <= int(row["frame"]) <= END}
        counts[name] = dict(histories=len(observations), native=native_checks, pinned=check_rows(saved))
    return all_roots, counts


def screen(starting):
    active = {(key, False): (movie, b"") for key, movie in starting.items()}
    terminal, updates, peak = [], 0, len(active)
    for frame in range(START + 1, END + 1):
        following = {}
        for (before, hopped), (movie, path) in active.items():
            buttons = AIR if before[0].state != 0 else hold.GROUND + tuple(raw | 128 for raw in AIR)
            for raw in buttons:
                assert updates < 12_000_000
                after = step(before, raw, frame)
                updates += 1
                pose, camera, timer = after
                took_off = hopped or bool(raw & 128)
                moves = path + bytes((raw,))
                if frame >= 6923 and pose.x16 + hold.optimistic(pose.speed, timer - 1) < 16 * (camera + 131):
                    continue
                if timer == 1:
                    projection = pose.x16 + hold.optimistic(pose.speed, BRIDGE - frame)
                    terminal.append(dict(frame=frame, x=pose.x16 / 16, camera=camera, speed=pose.speed,
                                         separation=pose.x16 / 16 - camera, projected=projection / 16,
                                         hopped=took_off, parent=movie, masks=list(moves)))
                else:
                    following.setdefault((after, took_off), (movie, moves))
        active = following
        assert len(active) <= 120_000
        peak = max(peak, len(active))
    assert not active
    score = lambda row: (row["separation"], row["projected"])
    ranked = sorted(terminal, key=score, reverse=True)
    eligible = [row for row in ranked if row["separation"] >= 132]
    return dict(updates=updates, terminal=len(terminal), peak=peak, held_132=len(eligible),
                joint_bound=sum(row["projected"] >= 911.625 for row in eligible),
                best=ranked[0], best_hop=next((row for row in ranked if row["hopped"]), None),
                qualifying=eligible[:12])


def witness(result):
    best = result["screen"]["best"]
    _, lines, indices, _ = hold.h.read_movie(ROOT / best["parent"])
    changes = [
        dict(frame=frame, length=1, buttons=hold.contact.fm2_pad(raw))
        for frame, raw in enumerate(best["masks"], START + 1)
    ]
    assert len(changes) == best["frame"] - START
    return hold.h.edited_movie(lines, indices, dict(edits=changes))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("check", "screen", "export"))
    args = parser.parse_args()
    if args.stage == "export":
        result = json.loads((OUT / "screen.json").read_text())
        (OUT / "best-hold.fm2").write_bytes(witness(result))
        return
    starting, counts = roots()
    result = dict(roots=len(starting), matches=counts)
    if args.stage == "screen":
        result["screen"] = screen(starting)
        OUT.mkdir(exist_ok=True)
        (OUT / "screen.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
