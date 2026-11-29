#!/usr/bin/env python3
"""Bound the return after a high first reach of the NES 4-2 east wall."""

import csv
import json
from pathlib import Path
import sys


ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "experiments/E320-four-two-fast-release-source"))
import carry


ARCHIVE = ROOT / "local/experiments"
E122_MOVIE = ROOT / "experiments/E122-four-two-facing-clip-exit/candidates/world-eight-7711.fm2"
E146_EVIDENCE = ROOT / "experiments/E146-four-two-warp-opening-jumps/evidence.json"
SOURCE = ROOT / "external/smb1-disassembly/src"
READY, OPEN, LOCK, END = 7236, 7268, 7596, 7710
TICKS, RAW_CAP, BRAKE_CREDIT = 16, 40, 2
RIGHT_SIDE, WALL = 13, 992
WALL_CHECK, MOUTH = (WALL - RIGHT_SIDE) * TICKS, 813 * TICKS - 1


def sources():
    toolchain = carry.load(ROOT / "toolchain.json")
    verification = toolchain["game_disassembly"]["verification"]
    prg_hash = verification["source_files_sha256"]["src/prg.asm"]
    listing = ROOT / verification["assembly_listing_path"]
    listing_hash = verification["assembly_listing_sha256"]
    assert carry.digest(SOURCE / "prg.asm") == prg_hash
    assert carry.digest(listing) == listing_hash
    enemy_bytes = listing.read_text().split("E_GroundArea16:\n", 1)[1].splitlines()[0].split()
    assert enemy_bytes[1:] == ["FF", ".db", "$ff"]
    return {"prg_sha256": prg_hash, "listing_sha256": listing_hash}


def terrain(rows):
    folder = ARCHIVE / "E025/fresh-r000-001"
    columns = folder / "columns.csv"
    digest = carry.digest(columns)
    receipt = carry.load(folder / "validation.json")
    assert receipt["status"] == "complete" and receipt["output_sha256"][columns.name] == digest
    assert receipt["input_interventions"] == 0
    with columns.open(newline="") as stream:
        saved = {int(row["world_column"]): bytes.fromhex(row["tiles_hex"]) for row in csv.DictReader(stream)
                 if row["visit"] == "10" and 48 <= int(row["world_column"]) <= 63}
    assert set(saved) == set(range(48, 64))
    assert all(saved[x][2] == 0x61 for x in range(48, 60))
    assert all(saved[x] == bytes(11) + b"\x54\x54" for x in (60, 61))
    assert saved[62] == saved[63] == bytes([0x61] * 11 + [0x54, 0x54])
    assert (saved[50][8], saved[51][8], saved[58][8], saved[59][8]) == (0x10, 0x11, 0x10, 0x11)
    for f in (LOCK, LOCK + 1, 7635, END):
        r = rows[f]
        for column, expected in saved.items():
            base = (0x500 if column % 32 < 16 else 0x5D0) + column % 16
            assert bytes(r[base + y * 16] for y in range(13)) == expected, (f, column)
    return dict(columns_sha256=digest, roof_x=[768, 959], roof_y=64, shaft_x=[960, 991], floor_y=208,
                wall_x=WALL, pipe_top_y=160, left_pipe_x=[800, 831], right_pipe_x=[928, 959])


def evidence():
    source_proof = sources()
    rows, trace = carry.pin_samples(E122_MOVIE, ARCHIVE / "E122/fceux-retimed-roof-001")
    assert (carry.x16(rows[READY]), rows[READY][0xCE], rows[READY][0x57], rows[READY][0x705]) == (384, 176, 0, 0)
    assert carry.camera(rows[LOCK]) == 770 and carry.x16(rows[LOCK]) == 14113
    assert rows[END][0x0E] == 8 and rows[END + 1][0x0E] == 3
    for frame in range(LOCK, END + 1):
        r = rows[frame]
        assert (r[0x6D6], r[0x723], r[0x754], r[0x704], r[0x3A1]) == (6, 1, 1, 0, 0)
        assert not any(r[0x0F:0x15]) and carry.camera(r) == 770
    cap = carry.load(E146_EVIDENCE)["model"]
    assert cap["terminal_frame"] == OPEN and cap["terminal_leaders"] == 0
    opening = ROOT / cap["report"]
    assert carry.digest(opening) == cap["report_sha256"]
    outcomes = carry.load(opening)
    initial = int(cap["terminal_x"] * TICKS)
    assert initial == carry.x16(rows[OPEN]) == outcomes["layers"][-1]["best_x_ticks"]

    earliest = OPEN + (WALL_CHECK - initial + RAW_CAP - 1) // RAW_CAP
    last_before = initial + (earliest - OPEN - 1) * RAW_CAP
    assert last_before < WALL_CHECK <= last_before + RAW_CAP
    reset_x = WALL_CHECK - TICKS
    early_steps, high_y, fall_credit = 8, 7, 5
    first_retreat_x = reset_x - RAW_CAP * early_steps
    assert first_retreat_x // TICKS + 2 >= 960
    assert high_y + early_steps * fall_credit + 32 < 160
    assert early_steps * BRAKE_CREDIT == TICKS
    moves = tuple(min(RAW_CAP, BRAKE_CREDIT * f) for f in range(1, END - earliest + 1))
    deadline = reset_x - sum(moves)
    return dict(sources=source_proof, terrain=terrain(rows), movie_sha256=carry.digest(E122_MOVIE),
                trace_sha256=trace, opening_sha256=cap["report_sha256"], opening_x=initial / TICKS,
                wall_check_x=WALL_CHECK / TICKS, earliest_wall_update=earliest,
                previous_update_x=last_before / TICKS, relaxed_reset_x=reset_x / TICKS,
                first_retreat_terrain_x_floor=first_retreat_x / TICKS, first_retreat_y_ceiling=47,
                deadline=END, westward_updates=len(moves), granted_retreat=sum(moves) / TICKS,
                deadline_x_floor=deadline / TICKS, mouth_x_limit=MOUTH / TICKS,
                miss_pixels=(deadline - MOUTH) / TICKS)


if __name__ == "__main__":
    print(json.dumps(evidence(), indent=2, sort_keys=True))
