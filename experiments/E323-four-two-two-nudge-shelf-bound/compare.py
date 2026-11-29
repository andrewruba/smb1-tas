#!/usr/bin/env python3
"""Bound the fixed stock NES two-nudge shelf using saved E318 observations."""

import json
from pathlib import Path
import sys


ROOT = Path(__file__).resolve().parents[2]
E318 = ROOT / "experiments/E318-four-two-early-charged-wall-jump"
ARCHIVE = ROOT / "local/experiments/E318"
SOURCE = ROOT / "external/smb1-disassembly/src/prg.asm"
sys.path.insert(0, str(ROOT / "experiments/E200-four-two-clip-jump-edge"))
from bound import camera, digest, input_class, movement, position, rows, search, step, verify_control


SHELF, CHECKPOINT, TARGET = 6813, 6843, 9026
PHASES = range(0, 256, 4)
CHARGED = range(208, 256, 4)
PER_PHASE = 100_000
TOTAL_LIMIT = 3_000_000


def load(path):
    return json.loads(path.read_text())


def tile(ram, x, y):
    column = (x // 16) % 32
    start = 0x500 if column < 16 else 0x5D0
    return ram[start + column % 16 + (y & ~15) - 32]


def horizontal_arc(floor, force):
    """Return pre-foot X and motion after the two zero-speed corrections."""
    x, speed = floor + 2*16, 0
    motion = {}
    for frame in range(6799, SHELF + 1):
        whole, force = divmod(force + (208 if frame == 6799 else 416), 256)
        speed = min(24, speed + whole)
        x += speed
        motion[frame] = x, speed, force
    return motion


def source_control():
    source = SOURCE.read_text()
    for text in ("MaxRightXSpdData:\n\t.db $28, $18, $10", "FrictionData:\n\t.db $e4, $98, $d0",
                 "CheckForJumping:", "LRAir:", "LandPlyr:", "ImpedePlayerMove:", "ScrollHandler:"):
        assert text in source
    return digest(SOURCE)


def archived_control():
    summary = load(E318 / "evidence.json")
    episode, evidence = next(iter(summary["pinned"].items()))
    pinned = ARCHIVE / "pinned-early-wall-jump"
    trace = pinned / "trace.csv"
    validation = load(pinned / "validation.json")
    tools = load(ROOT / "toolchain.json")
    assert validation["status"] == "complete"
    assert validation["hashes"]["rom"] == tools["baseline"]["rom_file_sha256"]
    assert validation["hashes"]["emulator"] == tools["fceux"]["binary_sha256"]
    assert validation["hashes"]["movie"] == evidence["sha256"] == digest(E318 / evidence["movie"])
    assert validation["trace_sha256"] == evidence["trace_sha256"] == digest(trace)
    saved = {int(row["frame"]): bytes.fromhex(row["ram_hex"]) for row in rows(trace)}
    assert sorted(saved) == list(range(6789, CHECKPOINT + 1))
    assert all(len(p) == 2048 and (p[0x0E], p[0x75F], p[0x75C], p[0x754], p[0x704]) == (8, 3, 1, 1, 0)
               for p in saved.values())
    native_trace = ARCHIVE / "carries/trace.csv"
    assert digest(native_trace) == summary["carry"]["native"]["trace_sha256"]
    native = {int(row["frame"]): bytes.fromhex(row["ram_hex"]) for row in rows(native_trace)
              if row["episode_id"] == episode and 6789 <= int(row["frame"]) <= CHECKPOINT}
    assert len(native) == evidence["matched"] == 46 and all(saved[f] == ram for f, ram in native.items())

    floor = saved[6796]
    assert (position(floor), floor[0xCE], floor[0x1D], movement(floor), camera(floor)) == (
        7673, 128, 0, (0, 28, 1, 2, 2, True, 0), 361)
    assert saved[6795][0xCE] == 127 and saved[6795][0x1D] != 0 and floor[0x0D] & 128 == 0
    for frame, pad, y in ((6797, 193, 124), (6798, 64, 120)):
        before, after = saved[frame - 1], saved[frame]
        x_probe = position(before) // 16 + 2
        assert tile(before, x_probe, y+24) == 0x52
        assert position(after) - position(before) == 16
        assert (after[0xCE], after[0x1D], after[0x6FC], after[0x490], after[0x785]) == (y, 1, pad, 253, 16)
        assert movement(after) == (0, 236, 0, 2, 2, True, 0)
    assert tile(saved[6798], position(saved[6799]) // 16 + 2, saved[6799][0xCE] + 24) == 0
    projected = horizontal_arc(position(floor), 236)
    for frame, (x, speed, force) in projected.items():
        p = saved[frame]
        assert (position(p), camera(p), p[0x6FC], movement(p)) == (
            x, 361, 65, (speed, force, speed, 2, 1, True, 0))

    before, shelf = saved[SHELF - 1], saved[SHELF]
    y_speed = int.from_bytes(before[0x9F:0xA0], signed=True)
    y_before_foot = before[0xCE] + y_speed + (before[0x416] + before[0x433]) // 256
    assert y_speed >= 0 and 112 <= y_before_foot <= 116
    foot_tiles = [tile(before, position(shelf)//16 + offset, y_before_foot+32) for offset in (3, 12)]
    assert foot_tiles == [0x52, 0x52]
    assert (shelf[0xCE], shelf[0x1D], shelf[0x490], shelf[0x785]) == (112, 0, 255, 1)
    assert (position(shelf), movement(shelf), position(shelf)//16-camera(shelf)) == (
        7893, (24, 124, 24, 2, 1, True, 0), 132)
    for frame in range(SHELF + 1, CHECKPOINT + 1):
        before, after = saved[frame - 1], saved[frame]
        assert before[0x490] == after[0x490] == 255
        pad = after[0x6FC]
        ground = before[0x1D] == 0
        jump = ground and bool(pad & ~before[0x0D] & 128)
        expected = step(movement(before), *input_class(pad, ground, ground and not jump))
        assert expected == movement(after) and position(after) - position(before) == expected[0], frame
    end = saved[CHECKPOINT]
    assert (position(end), movement(end)[0], position(end)//16-camera(end)) == (9010, 40, 132)
    return dict(movie_sha256=evidence["sha256"], trace_sha256=digest(trace),
                native_trace_sha256=digest(native_trace), native_matches=len(native),
                fixed_air_matches=len(projected), checked_shelf_updates=CHECKPOINT-SHELF,
                shelf_x=position(shelf)/16, shelf_force=shelf[0x705], shelf_pre_foot_y=y_before_foot,
                shelf_foot_tiles=foot_tiles, end_x=position(end)/16)


def model_witness(start, force):
    x = round(start*16)
    motion = (24, force, 24, 2, 1, True, 0)
    for frame in range(SHELF + 1, CHECKPOINT + 1):
        pad = {6815: 66, 6816: 193}.get(frame, 65)
        motion = step(motion, *input_class(pad, frame <= 6816, frame <= 6815))
        x += motion[0]
    assert (x, motion[0]) == (TARGET, 40)
    return dict(shelf_x=start, force=force, end_x=x/16, end_speed=motion[0])


def compare():
    source_hash = source_control()
    control = archived_control()
    e122_hash, e122_checks = verify_control()
    archive = ROOT / "experiments/E314-four-two-phased-corner-prep/evidence.json"
    first_foot = load(archive)["search"]["screen"]["leading_by_facing"]["2"]
    assert (first_foot["x"], first_foot["camera"]) == (473.6875, 361)
    floor = round(16*first_foot["x"]) - 16 + 15 + 6*16
    approaches = [horizontal_arc(floor, force)[SHELF] for force in CHARGED]
    assert {r[1] for r in approaches} == {24}
    shelf = max(r[0] for r in approaches)
    carried_forces = sorted({r[2] for r in approaches})
    assert (floor, shelf, carried_forces) == (7674, 7896, list(range(96, 144, 4)))

    outcomes = []
    for force in PHASES:
        farthest, visits = search(SHELF, shelf, (24, force, 24, 2, 1, True, 0), PER_PHASE)
        outcomes.append((force, farthest/16, (TARGET-farthest+shelf)/16, visits))
    advances = sum(row[3] for row in outcomes)
    assert advances <= TOTAL_LIMIT
    best = min(row[2] for row in outcomes)
    interval = min(row[2] for row in outcomes if row[0] in carried_forces)
    actual_best = next(r[1] for r in outcomes if r[0] == control["shelf_force"])
    assert actual_best - shelf/16 + control["shelf_x"] == control["end_x"]
    return dict(source_sha256=source_hash, e314_evidence_sha256=digest(archive),
                e318=control, e122=dict(trace_sha256=e122_hash, checked_updates=e122_checks),
                proof=dict(first_foot_x=first_foot["x"], floor_x=floor/16, shelf_x=shelf/16,
                           shelf_speed=24, immediate_right_shelf_forces=carried_forces),
                target_x=TARGET/16, transitions=advances, model_max_x=max(r[1] for r in outcomes),
                minimum_shelf_x=best, best_forces=[r[0] for r in outcomes if r[2] == best],
                immediate_right_minimum_shelf_x=interval,
                immediate_right_model_max_x=max(r[1] for r in outcomes if r[0] in carried_forces),
                model_witnesses=[model_witness(best, 232), model_witness(interval, 124)],
                columns=["force", "maximum_x6843", "minimum_shelf_x", "transitions"],
                phases=outcomes, new_emulator_inputs=0)


if __name__ == "__main__":
    print(json.dumps(compare(), indent=2))
