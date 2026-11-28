#!/usr/bin/env python3
"""Compare walking and jumping while the NES 4-2 screen is held."""

import argparse
import csv
from dataclasses import replace
from functools import cache
from itertools import product
import json
from pathlib import Path
import sys


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
LOCAL = ROOT / "local/experiments"
OUT = LOCAL / "E214"
sys.path[:0] = [str(ROOT / "experiments/E167-one-one-early-stair-input-screen"), str(ROOT / "scripts")]
import screen_contact as contact
import try_inputs as h


END, BRIDGE = 6964, 6982
MAX_STATES, MAX_UPDATES = 120_000, 12_000_000
ARCHIVES = {
    "side-0": "6162194fd40558801b3aa8f086fa71c02e13d49c17c051851ff5963b29dea53f",
    "side-1": "a9fcc9fcb9a0b34e5d42b5aa6c348397399e21731fe6b76408eb0414a3cea0f0",
}
CONTROLS = {
    "hold": ("E195/fceux-longer-hold-002", "E195-four-two-last-held-pixel/candidates/longer-hold.fm2", 6948),
    "release": ("E195/fceux-earlier-release-002", "E195-four-two-last-held-pixel/candidates/earlier-release.fm2", 6948),
    "later": ("E151/fceux-held-camera-001", "E151-four-two-second-strip-underpass/candidates/held-camera.fm2", 6949),
    "east": ("E154/fceux-early-001", "E154-four-two-early-inward-strip/candidates/earlier-launch.fm2", 6948),
    "crest": ("E178/fceux-hold-001", "E178-four-two-crest-steering/candidates/best-camera-hold.fm2", 6948),
}
AIR = (64, 65, 66, 67)
GROUND = tuple((64 * b) | (8 * up) | (4 * down) | lr
               for b, up, down, lr in product(range(2), range(2), range(2), range(4)))


def digest(path):
    return contact.physics.digest(path)


def rows(path):
    with path.open(newline="") as stream:
        yield from csv.DictReader(stream)


def camera(ram):
    return 256 * ram[0x71A] + ram[0x71C]


def ground_after(branch):
    return branch + 11


def advance(key, raw, reaches_floor=False):
    pose, cam, timer = key
    if pose.state == 0 and raw & 128:
        # The grounded Down filter runs before the fresh-jump dispatch.
        if raw & 4 and raw & 3:
            raw &= ~15
        pose = replace(pose, state=1)
    motion = contact.motion(pose, raw)
    return replace(motion, state=0 if reaches_floor else motion.state, collision=255), cam, timer - 1


def setup():
    tools = json.loads((ROOT / "toolchain.json").read_text())
    terrain = LOCAL / "E025/fresh-r000-001/columns.csv"
    assert digest(terrain) == "4309d466ed8784a2ca0293f1207937f4bf533fc9ac98ec90146a87bcc3a8b477"
    columns = {int(row["world_column"]): bytes.fromhex(row["tiles_hex"])
               for row in rows(terrain) if row["visit"] == "9"}
    for column in (52, 53, 54, 55, 56):
        assert columns[column][8:11] == bytes(3) and columns[column][11] == 0x54
    roots = {}
    checked = {}
    for name, (relative, movie, branch) in CONTROLS.items():
        folder = LOCAL / relative
        report = json.loads((folder / "validation.json").read_text())
        path = folder / "trace.csv"
        assert report["status"] == "complete" and report["trace_sha256"] == digest(path)
        native_movie = ROOT / "experiments" / movie
        assert report["hashes"]["movie"] == digest(native_movie)
        assert report["hashes"]["emulator"] == tools["fceux"]["binary_sha256"]
        assert report["hashes"]["rom"] == tools["baseline"]["rom_file_sha256"]
        saved = {int(row["frame"]): bytes.fromhex(row["ram_hex"]) for row in rows(path)
                 if branch <= int(row["frame"]) <= END}
        start = saved[branch]
        assert (start[0xCE], start[0x9F], start[0x1D], start[0x416], start[0x433]) == (134, 4, 1, 216, 0)
        root = (contact.physics.extract(start), camera(start), start[0x785])
        roots.setdefault((branch, root), native_movie)
        checked[name] = 0
        for frame in range(branch + 1, branch + root[-1]):
            before, after = saved[frame - 1], saved[frame]
            assert before[0x0E] == after[0x0E] == 8
            assert after[0x1D] == (0 if frame >= ground_after(branch) else 1)
            state = contact.physics.extract(before), camera(before), before[0x785]
            predicted = advance(state, after[0x6FC], frame == ground_after(branch))
            assert predicted == (contact.physics.extract(after), camera(after), after[0x785]), (name, frame)
            checked[name] += 1
    return roots, checked


@cache
def optimistic(speed, updates):
    return sum(min(40, max(0, speed) + 2 * num) for num in range(1, updates + 1))


def archived():
    roots, checked = setup()
    archive_counts = {}
    for name, pin in ARCHIVES.items():
        folder = LOCAL / "E195" / f"{name}-001"
        manifest = json.loads((folder / "run.json").read_text())
        path = folder / "trace.csv"
        assert manifest["status"] == "complete" and manifest["counters"]["control_replays"] == 1
        assert manifest["outputs_sha256"][path.name] == digest(path) == pin
        archive_counts[name] = 0
        for row in rows(path):
            if row["frame"] != "6948":
                continue
            ram = bytes.fromhex(row["ram_hex"])
            assert (ram[0xCE], ram[0x9F], ram[0x1D], ram[0x416], ram[0x433]) == (134, 4, 1, 216, 0)
            assert (ram[0x0E], ram[0xB5], ram[0x704], ram[0x723]) == (8, 1, 0, 0)
            pose, cam, timer = contact.physics.extract(ram), camera(ram), ram[0x785]
            if timer <= 1 or pose.x16 + optimistic(pose.speed, timer - 1) < 16 * (cam + 131):
                continue
            archive_counts[name] += 1
            key = 6948, (pose, cam, timer)
            if key not in roots:
                movie = folder / "candidates" / f"{row['episode_id']}.fm2"
                assert digest(movie) == manifest["candidate_sha256"][movie.name]
                roots[key] = movie
    return roots, checked, archive_counts


def offer(destination, state, path, launched):
    pose, cam, timer = state
    pending_floor = ground_after(path[0]) if pose.state == 1 and not launched else None
    identity = (replace(pose, x16=0), cam, timer, pending_floor, launched)
    earlier = destination.get(identity)
    if earlier is None or earlier[0][0].x16 < pose.x16:
        destination[identity] = (state, path, launched)


def screen(roots):
    by_frame = {}
    for (frame, state), movie in roots.items():
        by_frame.setdefault(frame, []).append((state, str(movie.relative_to(ROOT))))
    active, terminal, counts = {}, [], []
    updates = 0
    for frame in range(min(by_frame) + 1, END + 1):
        for state, movie in by_frame.get(frame - 1, []):
            offer(active, state, (frame - 1, movie, b""), False)
        following = {}
        for state, (branch, movie, history), launched in active.values():
            pose, _, _ = state
            buttons = GROUND + tuple(raw | 128 for raw in AIR) if pose.state == 0 else AIR
            for raw in buttons:
                assert updates < MAX_UPDATES
                after = advance(state, raw, frame == ground_after(branch))
                updated, cam, timer = after
                updates += 1
                assert 836 * 16 <= updated.x16 < 900 * 16
                if updated.x16 + optimistic(updated.speed, timer - 1) < 16 * (cam + 131):
                    continue
                path = (branch, movie, history + bytes([raw]))
                jump = launched or bool(raw & 128)
                if timer == 1:
                    projected = updated.x16 + optimistic(updated.speed, BRIDGE - frame)
                    terminal.append(dict(frame=frame, x=updated.x16 / 16, camera=cam,
                                         offset=updated.x16 / 16 - cam, speed=updated.speed,
                                         projected=projected / 16, jumped=jump, branch=branch,
                                         parent=movie, masks=list(path[2])))
                else:
                    offer(following, after, path, jump)
        assert len(following) <= MAX_STATES
        counts.append(dict(frame=frame, states=len(following), updates=updates))
        active = following
    def lead(options):
        return max(options, key=lambda row: (row["offset"], row["projected"]), default=None)
    passing = [row for row in terminal if row["offset"] >= 132 and row["projected"] >= 911.625]
    return dict(updates=updates, terminal=len(terminal), passing=len(passing), counts=counts,
                best=lead(terminal), best_jump=lead(row for row in terminal if row["jumped"]),
                selected=sorted(passing, key=lambda row: (-row["projected"], -row["offset"]))[:12])


def export(report):
    exported = OUT / "candidates"
    exported.mkdir(exist_ok=False)
    variants = [("best-jump", report["result"]["best_jump"]),
                ("best", report["result"]["best"])]
    variants.extend((f"passing-{number:02d}", candidate)
                    for number, candidate in enumerate(report["result"]["selected"], 1))
    for name, row in variants:
        if not row:
            continue
        _, lines, indices, _ = h.read_movie(ROOT / row["parent"])
        edits = [dict(frame=frame, length=1, buttons=contact.fm2_pad(raw))
                 for frame, raw in enumerate(row["masks"], row["branch"] + 1)]
        (exported / f"{name}.fm2").write_bytes(h.edited_movie(lines, indices, dict(edits=edits)))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("check", "screen", "export"))
    args = parser.parse_args()
    if args.stage == "check":
        roots, validated, archives = archived()
        print(dict(roots=len(roots), validated=validated, archives=archives))
        return
    path = OUT / "screen.json"
    if args.stage == "export":
        export(json.loads(path.read_text()))
        return
    roots, validated, archives = archived()
    findings = screen(roots)
    OUT.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(dict(roots=len(roots), validated=validated, archives=archives,
                                    result=findings), indent=2) + "\n")
    print({key: value for key, value in findings.items() if key not in ("counts", "selected")})


if __name__ == "__main__":
    main()
