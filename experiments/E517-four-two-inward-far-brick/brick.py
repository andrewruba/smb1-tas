#!/usr/bin/env python3
"""Check an inward last-brick contact in stock NES 4-2."""

from collections import Counter
import csv
from importlib.util import module_from_spec, spec_from_file_location
from itertools import product
import json
from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
LOCAL = ROOT / "local/experiments"
OUT = LOCAL / "E517"
E514 = HERE.parent / "E514-four-two-early-tall-pipe-rehop"
MOVIE = E514 / "candidates/early-tall-from-shallow.fm2"
FIRST, SCOUT = 7092, 7138
PIXEL = 16
SELECTED = "left-7094-a1-brake7102"
WITNESS = HERE / "candidates/inward-shallow-brick.fm2"

spec = spec_from_file_location("e517_restart", HERE.parent / "E501-four-two-last-brick-restart/restart.py")
restart = module_from_spec(spec)
spec.loader.exec_module(restart)
carry, audit = restart.carry, restart.audit
carry.OUT = OUT


def controls():
    proof = carry.load(E514 / "evidence.json")["pinned"]
    rows, trace = carry.pin_samples(MOVIE, LOCAL / "E514/fceux-early-tall")
    assert (carry.digest(MOVIE), trace) == (proof["movie_sha256"], proof["trace_sha256"])
    assert all(carry.digest(audit.GAME_DIR / file) == sha for file, sha in audit.GAME_SOURCE.items())
    row = rows[FIRST]
    assert (carry.x16(row), row[0xCE], row[0x57], row[0x1D], row[0x33], row[0x785]) == (19809, 64, 40, 0, 1, 0)
    assert carry.camera(row) == 1126 and not row[0x6FC] & 128
    assert carry.x16(rows[7121]) == 20969 and rows[7121][0x57] == 40
    tiles = {f"{x},{y}": audit.tile(rows[7121], x, y) for x, y in product(range(1280, 1313, 16), (128, 144, 160))}
    assert tiles["1280,144"] and tiles["1296,144"]
    assert not any(value for pos, value in tiles.items() if not pos.endswith(",144"))
    return rows, dict(movie_sha256=proof["movie_sha256"], trace_sha256=trace, ground=carry.pose(FIRST, row), terrain=tiles)


def tapes():
    for (label, setup), f, hold, brake in product(
        (("left", carry.BRAKE), ("both", carry.BOTH)), (7094, 7095), range(1, 5), (0, *range(7102, 7114))
    ):
        changes = [(7093, 7093, setup)]
        if brake:
            changes.append((brake, SCOUT, carry.BRAKE))
        yield f"{label}-{f}-a{hold}-brake{brake}", carry.route(FIRST, SCOUT, ((f, hold),), changes)


def later_tapes():
    for f, hold, brake in product(range(7095, 7098), (5, 6, 8, 12, 18, 24), range(7108, 7113)):
        changes = ((7093, 7093, carry.BRAKE), (brake, SCOUT, carry.BRAKE))
        yield f"late-{f}-a{hold}-brake{brake}", carry.route(FIRST, SCOUT, ((f, hold),), changes)


def arrival_limits(root):
    # Give two whole speed units of braking each step before the probe.
    # Walking caps selected before takeoff cannot increase this envelope.
    projected = {f: carry.x16(root) + sum(min(40, 2*(f-k)) for k in range(FIRST+1, f+1))
                 for f in range(7119, SCOUT + 1)}
    first_east = min(f for f, x in projected.items() if x >= 1309*PIXEL)
    held_dx = sum(min(40, (255+456*n)//256) for n in range(1, 16))
    best_integer_gain = (PIXEL-1+5*PIXEL+held_dx)//PIXEL
    return dict(first_nonpositive_x1309_date=first_east,
                x_bound_at_7130_x16=projected[7130], x_bound_at_7131_x16=projected[7131],
                max_15_update_recovery_x16=held_dx, max_integer_gap_from_112=112+best_integer_gain)


def native(name, end, cases, pinned, limit):
    windows = ((FIRST, end),)
    job = carry.job_for(MOVIE, FIRST, end, cases, windows)
    assert len(job["trials"]) <= limit
    data, receipt = carry.batch(name, MOVIE, job, True)
    restored = data.pop("baseline")
    assert all(restored[f] == pinned[f] for f in range(FIRST, min(end, max(pinned))+1))
    return data, receipt


def compare(data):
    counts = Counter()
    first, roof, west, east, matched = [], [], [], [], []
    highest_gap = 0
    for name, rows in data.items():
        prior = None
        for f, ram in rows.items():
            if carry.live(ram):
                x = carry.x16(ram)
                y = ram[0xCE]
                if f in (7094, 7095) and ram[0x1D] == 1 and ram[0x6FC] & 128:
                    prepare = carry.signed(ram[0x9F])
                    counts[f"launch_vertical_speed_{prepare}"] += 1
                if x >= 1267*PIXEL:
                    matched.append((f, name))
                if 1268*PIXEL <= x < 1312*PIXEL:
                    highest_gap = max(highest_gap, x//PIXEL - carry.camera(ram))
                if 1268*PIXEL <= x < 1312*PIXEL and 112 <= y <= 135:
                    if ram[0x1D] == 0 and y == 112:
                        roof.append((f, name, ram))
                    if ram[0x57] >= 128:
                        west.append((f, name, ram))
                    if prior and ram[0x57] == 0 and ram[0x785] == 16:
                        if not prior[0x785]:
                            first.append((f, name, ram))
                        if not ram[0x490] & 2 and carry.x16(ram) > carry.x16(prior):
                            east.append((f, name, ram))
            prior = ram
    def point(entry):
        f, name, row = entry
        return carry.pose(f, row) | dict(trial=name)
    return east, dict(counts=dict(counts), plant_clearance_trials=len({name for _, name in matched}),
                      max_gap_at_strip=highest_gap,
                      brick_supports=len(roof), first_roof=point(min(roof)) if roof else None,
                      leftward_strip_samples=len(west), first_left=point(min(west)) if west else None,
                      initial_resets=len(first), first_reset=point(min(first)) if first else None,
                      east_corrections=len(east), first_east=point(min(east)) if east else None)


def pin_shallow(native, receipt):
    archive = OUT / "fceux-inward-shallow"
    frames, trace = carry.pin_samples(WITNESS, archive)
    digest = carry.digest(WITNESS)
    assert digest == receipt["candidates"][SELECTED + ".fm2"] and frames == native
    assert frames[7126][0x1D] == 0 and (carry.x16(frames[7126]), frames[7126][0xCE],
            carry.signed(frames[7126][0x57]), frames[7126][0x785]) == (20598, 112, -2, 0)
    with (archive / "hooks.csv").open(newline="") as stream:
        hooks = [row for row in csv.DictReader(stream) if row["frame"] == "7126"
                 and row["site"] in ("foot_check", "ground_land", "impede")]
    assert [row["site"] for row in hooks] == ["foot_check", "ground_land"]
    assert (hooks[-1]["y"], hooks[-1]["s4"]) == ("113", "1")
    return dict(movie_sha256=digest, trace_sha256=trace, matching_native_samples=len(native),
                pre_ground_y=int(hooks[-1]["y"]), contact_depth=int(hooks[-1]["s4"]),
                points=[carry.pose(f, frames[f]) for f in (7092, 7093, 7094, 7125, 7126, 7127)])


def main():
    pinned, proof = controls()
    data, receipt = native("scout", SCOUT, tapes(), pinned, 208)
    early_east, report = compare(data)
    later, second_receipt = native("late", SCOUT, later_tapes(), pinned, 90)
    late_east, held = compare(later)
    assert receipt["advances"] + second_receipt["advances"] <= 31_500
    if early_east or late_east:
        raise RuntimeError("A real eastward correction earns the bounded reset continuation.")
    playback = pin_shallow(data[SELECTED], receipt)
    receipt.pop("candidates")
    second_receipt.pop("candidates")
    print(json.dumps(dict(control=proof, limits=arrival_limits(pinned[FIRST]), scout=report | dict(receipt=receipt),
                          late=held | dict(receipt=second_receipt), pinned=playback), indent=2))


if __name__ == "__main__":
    main()
