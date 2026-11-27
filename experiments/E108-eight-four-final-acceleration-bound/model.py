#!/usr/bin/env python3
"""Finite ordinary horizontal movement bound for the last SMB1 room."""

import csv
from hashlib import file_digest
from itertools import product
import json
from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
LOCAL = ROOT / "local" / "experiments"
BASELINE = LOCAL / "E017" / "physics-baseline-001"
COMPARISON = LOCAL / "E037" / "fceux-final-001"
TILES = LOCAL / "E025" / "fresh-r000-001"
START, CAP_FRAME, VALIDATE_END, AXE_DEADLINE = 17589, 17621, 17626, 17866
MAX_STATES, MAX_TRANSITIONS = 350_000, 80_000_000
TICKS = 16
SPEED_CAP = 40
AXE_X = 4804 * TICKS
INIT = (0, 0, 0, 1, 0, False, 0)
FIELDS = {
    "x_page": 0x6D, "x": 0x86, "x_sub": 0x400, "x_speed": 0x57,
    "x_force": 0x705, "x_absolute": 0x700, "facing": 0x33, "moving": 0x45,
    "running_speed": 0x703, "running_timer": 0x783, "state": 0x1D,
    "collision": 0x490, "side_timer": 0x785, "saved_pad": 0x6FC, "previous_ab": 0x0D,
    "world": 0x75F, "level": 0x75C, "mode": 0x770, "task": 0x772,
    "engine": 0x0E, "area_type": 0x74E, "swimming": 0x704,
}
RAW_MASKS = tuple(lr | down | up | b for lr, down, up, b in
                  product(range(4), (0, 4), (0, 8), (0, 64)))


def digest(path):
    with path.open("rb") as stream:
        return file_digest(stream, "sha256").hexdigest()


def input_class(raw, filter_ground, ground):
    raw_lr = raw & 3
    effective = 0 if filter_ground and (raw & 4) else raw_lr
    return raw_lr, effective, bool(raw & 127), bool(raw & 64), ground


CHOICES = tuple(dict.fromkeys(
    input_class(mask, filter_ground, ground)
    for mask, filter_ground, ground in product(RAW_MASKS, (False, True), (False, True))
))


def step(key, raw_lr, lr, non_a, b, ground):
    speed, force, absolute, facing, moving, running, timer = key
    timer = max(timer - 1, 0)
    ground_run = ground and lr == moving
    run_cap = (ground_run and (b or timer)) or (not ground and absolute >= 25)
    if ground_run and b:
        timer = 10
    cap = SPEED_CAP if run_cap else 24
    friction = 228 if run_cap else (208 if running or absolute >= 33 else 152)
    if facing != moving:
        friction *= 2
    if ground:
        if absolute >= 28:
            running = True
        elif non_a:
            if raw_lr == moving:
                running = False
            elif absolute < 11:
                moving = facing
                speed = force = 0
        if lr:
            facing = lr
    if ground or lr:
        if lr or speed:
            add = lr & 1 if lr else speed < 0
            delta, force = divmod(force + (friction if add else -friction), 256)
            speed = min(cap, speed + delta) if add else max(-cap, speed + delta)
        absolute = abs(speed)
    if speed:
        moving = 1 if speed > 0 else 2
    return speed, force, absolute, facing, moving, running, timer


def key_for(row):
    speed = row["x_speed"]
    if speed >= 128:
        speed -= 256
    return (speed, row["x_force"], row["x_absolute"], row["facing"], row["moving"],
            bool(row["running_speed"]), row["running_timer"])


def position(row):
    assert row["x_sub"] % TICKS == 0
    return (row["x_page"] * 256 + row["x"]) * TICKS + row["x_sub"] // TICKS


def load_trace(directory, retained_movie, full_ram=False):
    report = json.loads((directory / "validation.json").read_text())
    trace = directory / "trace.csv"
    assert report["status"] == "complete"
    assert report["hashes"]["movie"] == digest(retained_movie)
    expected = report["outputs"]["trace.csv"] if full_ram else report["trace_sha256"]
    assert digest(trace) == expected
    output = {}
    with trace.open(newline="") as stream:
        for row in csv.DictReader(stream):
            frame = int(row["frame"])
            if not START <= frame <= AXE_DEADLINE + 1:
                continue
            if full_ram:
                ram = bytes.fromhex(row["ram_hex"])
                output[frame] = {name: ram[addr] for name, addr in FIELDS.items()}
            else:
                output[frame] = {name: int(row[name]) for name in FIELDS}
    return output, report["hashes"], expected


def axe_tile(baseline_hashes):
    source = TILES / "columns.csv"
    report = json.loads((TILES / "validation.json").read_text())
    assert report["status"] == "complete"
    for key in ("movie", "rom", "emulator"):
        assert report["hashes"][key] == baseline_hashes[key]
    source_digest = digest(source)
    assert source_digest == report["output_sha256"]["columns.csv"]
    with source.open(newline="") as stream:
        loaded = next(row for row in csv.DictReader(stream)
                      if row["visit"] == "18" and 0xC5 in bytes.fromhex(row["tiles_hex"]))
    tile_x, tile_frame = int(loaded["world_column"]) * 16, int(loaded["frame"])
    assert tile_frame < AXE_DEADLINE and AXE_X == (tile_x - 12) * TICKS
    return dict(x=tile_x, loaded_frame=tile_frame, columns_sha256=source_digest)


def validate(trace):
    assert key_for(trace[START]) == INIT and position(trace[START]) == 4152 * TICKS
    checks = 0
    for frame in range(START + 1, VALIDATE_END + 1):
        before, after = trace[frame - 1], trace[frame]
        for row in (before, after):
            assert (row["world"], row["level"], row["mode"], row["task"],
                    row["engine"], row["area_type"], row["swimming"]) == (7, 3, 1, 3, 8, 3, 0)
            assert row["collision"] == 255 and row["side_timer"] == 0
        raw = after["saved_pad"]
        before_ground = before["state"] == 0
        new_a = raw & ~before["previous_ab"] & 128
        options = input_class(raw, before_ground, before_ground and not new_a)
        actual = key_for(after)
        assert step(key_for(before), *options) == actual, (frame, options, before, after)
        assert position(after) == position(before) + actual[0], frame
        checks += 1
    return checks


def search(baseline):
    frontier = {INIT: position(baseline[START])}
    counts, transitions = [], {}
    expanded = 0
    for frame in range(START + 1, CAP_FRAME + 1):
        following = {}
        for key, x in frontier.items():
            options = transitions.get(key)
            if options is None:
                options = tuple(dict.fromkeys(step(key, *choice) for choice in CHOICES))
                transitions[key] = options
            expanded += len(options)
            for next_key in options:
                next_x = x + next_key[0]
                if next_x > following.get(next_key, -1):
                    following[next_key] = next_x
        if len(following) > MAX_STATES or expanded > MAX_TRANSITIONS:
            raise RuntimeError(f"Model limit reached on frame {frame}")
        frontier = following
        bound = max(frontier.values())
        exact = position(baseline[frame])
        assert bound >= exact
        counts.append(dict(frame=frame, states=len(frontier), x_bound_ticks=bound,
                           baseline_x_ticks=exact, lead_ticks=bound - exact))
    return counts, expanded


def main():
    base_movie = ROOT / "movies/reference/happylee-smb-warps-1715M.fm2"
    comparison_movie = ROOT / "experiments/E037-startup-input-beam/candidates/final-peak.fm2"
    baseline, base_hashes, base_digest = load_trace(BASELINE, base_movie)
    comparison, comparison_hashes, comparison_digest = load_trace(
        COMPARISON, comparison_movie, full_ram=True
    )
    toolchain = json.loads((ROOT / "toolchain.json").read_text())
    for receipt in (base_hashes, comparison_hashes):
        assert receipt["emulator"] == toolchain["fceux"]["binary_sha256"]
        assert receipt["rom"] == toolchain["baseline"]["rom_file_sha256"]
    checks = {"R000": validate(baseline), "E037_final_peak": validate(comparison)}
    counts, expanded = search(baseline)

    for frame in range(CAP_FRAME, AXE_DEADLINE + 1):
        assert key_for(baseline[frame])[0] == SPEED_CAP
        if frame > CAP_FRAME:
            assert position(baseline[frame]) - position(baseline[frame - 1]) == SPEED_CAP
    assert baseline[AXE_DEADLINE]["mode"] == 1 and baseline[AXE_DEADLINE + 1]["mode"] == 2
    shortfall = AXE_X - position(baseline[AXE_DEADLINE])
    lead = counts[-1]["lead_ticks"]
    return dict(
        status="complete",
        source_sha256=digest(ROOT / "external/smb1-disassembly/src/prg.asm"),
        traces=dict(R000=base_digest, E037_final_peak=comparison_digest),
        axe_tile=axe_tile(base_hashes),
        verified_updates=checks, raw_masks=len(RAW_MASKS), movement_choices=len(CHOICES),
        expanded_transitions=expanded, ticks_per_pixel=TICKS,
        upper_x_on_17866=(position(baseline[AXE_DEADLINE]) + lead) / TICKS,
        required_lead_ticks=shortfall, final_lead_ticks=lead,
        remaining_ticks=shortfall - lead, frames=counts,
    )


if __name__ == "__main__":
    print(json.dumps(main(), indent=2))
