#!/usr/bin/env python3
"""Rank clear positive-speed approaches to the stock NES 4-2 corner."""

import csv
import json

from scout import OUT, ROOT, WIDER, WIDER_SHA, digest


TRACE = ROOT / "local/experiments/E122/fceux-ranked-approach-001"
BRANCH, CONTACT = 6772, 6789
MAX_STATES, MAX_TRANSITIONS = 500_000, 15_000_000


def position(ram):
    assert ram[0x400] % 16 == 0
    return (ram[0x6D] * 256 + ram[0x86]) * 16 + ram[0x400] // 16


def motion(x, speed, force, direction):
    if direction:
        cap, friction = (40, 456) if speed >= 25 else (24, 416)
        delta, force = divmod(force + (friction if direction == 1 else -friction), 256)
        speed = min(cap, speed + delta) if direction == 1 else speed + delta
    return x + speed, speed, force


def tile(ram, x, y):
    column = (x // 16) % 32
    base = 0x500 if column < 16 else 0x5D0
    return ram[base + column % 16 + (y & 240) - 32]


def probes(x, y, vertical_raw, ram):
    column = x // 16
    if vertical_raw >= 128 and y % 16 >= 4 and tile(ram, column + 8, y + 18):
        return "head"
    if vertical_raw < 128 and any(tile(ram, column + offset, y + 32) for offset in (3, 12)):
        return "foot"
    if not tile(ram, column + 2, y + 24) and tile(ram, column + 13, y + 24):
        return "right"
    return "clear"


def observe():
    report = json.loads((TRACE / "validation.json").read_text())
    path = TRACE / "trace.csv"
    toolchain = json.loads((ROOT / "toolchain.json").read_text())
    assert report["status"] == "complete"
    assert report["hashes"]["movie"] == digest(WIDER) == WIDER_SHA
    assert report["hashes"]["rom"] == toolchain["baseline"]["rom_file_sha256"]
    assert report["hashes"]["emulator"] == toolchain["fceux"]["binary_sha256"]
    assert digest(path) == report["trace_sha256"]
    with path.open(newline="") as stream:
        rows = {int(r["frame"]): bytes.fromhex(r["ram_hex"]) for r in csv.DictReader(stream)
                if BRANCH <= int(r["frame"]) <= CONTACT}
    assert all(b[0x33] == 2 and b[0x45] == 1 and b[0x703] == 40 for b in rows.values())
    for frame in range(BRANCH + 1, CONTACT + 1):
        prev, now = rows[frame - 1], rows[frame]
        direction = now[0x06FC] & 3
        x, speed, force = motion(position(prev), prev[0x57], prev[0x705], direction)
        y, vy = now[0xCE], now[0x9F]
        contact = frame == CONTACT
        assert probes(x, y, vy, now) == ("foot" if contact else "clear"), frame
        assert (x - 16 * contact, 0 if contact else speed, force) == (
            position(now), now[0x57], now[0x705]), frame
    return rows, report["trace_sha256"]


def rank(rows):
    initial_x, initial_speed = position(rows[BRANCH]), rows[BRANCH][0x57]
    states = {(initial_x, initial_speed, force): (force, b"") for force in range(256)}
    hits, count, history = {}, 0, []
    for frame in range(BRANCH + 1, CONTACT + 1):
        following = {}
        ram = rows[frame]
        for (x, speed, force), (first, path) in states.items():
            for direction in range(3):
                new = motion(x, speed, force, direction)
                count += 1
                if new[1] <= 0:
                    continue
                contact = probes(new[0], ram[0xCE], ram[0x9F], ram)
                if frame == CONTACT and contact == "foot":
                    hits.setdefault(new, (first, path + bytes((direction,))))
                if frame < CONTACT and contact == "clear":
                    following.setdefault(new, (first, path + bytes((direction,))))
        assert len(following) <= MAX_STATES and count <= MAX_TRANSITIONS, (frame, len(following), count)
        states = following
        history.append(dict(frame=frame, retained=len(states), hits=len(hits)))
    bound = max(x for x, _, _ in hits)
    parent_pre_contact = position(rows[CONTACT]) + 16
    strongest = sorted((x, speed, force, first, list(path)) for (x, speed, force), (first, path) in hits.items()
                       if x == bound)
    return dict(transitions=count, frames=history, total_hits=len(hits), parent_x=parent_pre_contact / 16,
                maximum_x=bound / 16, tied_states=len(strongest), first_twelve=strongest[:12])


if __name__ == "__main__":
    observations, trace_hash = observe()
    result = dict(control_trace_sha256=trace_hash, verified_updates=CONTACT - BRANCH, **rank(observations))
    with (OUT / "clearance.json").open("x") as stream:
        json.dump(result, stream, indent=2)
        stream.write("\n")
    print({key: value for key, value in result.items() if key != "frames"})
