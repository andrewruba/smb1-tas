#!/usr/bin/env python3
"""Observe late jumps into the underside of the second 4-2 brick strip."""

import argparse
from collections import Counter, defaultdict
from itertools import groupby, product
import json
from pathlib import Path
import subprocess
import sys


ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "local/experiments/E399"
sys.path.insert(0, str(ROOT / "experiments/E382-four-two-second-strip-restart"))
import restart


setup = restart.approach
geo = setup.geometry
FIRST, LAST = 6921, 6982
FIRST_HEAD, LAST_RESET = 6928, 6960
LAUNCHES = range(6922, 6945)
HOLDS = (1, 4, 8, 11, 18)
COLUMNS = tuple(range(800, 945, 16))
STRIP = (0xC0, 0xC1)
RB, LB = "R.....B.", ".L....B."
TICKS = 16


def ram_tile(ram, x, y):
    column = (x // 16) % 32
    return ram[(0x500 if column < 16 else 0x5D0) + column % 16 + y - 32]


def controls_and_tiles():
    controls, stock = restart.controls_and_terrain()
    path = ROOT / "local/experiments/E130/fceux-fast-descent-001/trace.csv"
    origin = next(bytes.fromhex(row["ram_hex"]) for row in geo.rows(path) if int(row["frame"]) == FIRST)
    tiles = {(x, y): ram_tile(origin, x, y) for x, y in product(COLUMNS, range(32, 225, 16))}
    assert all(tiles[index] == value for index, value in stock.items())
    assert [tiles[x, 144] for x in COLUMNS if x >= 864] == [0xC0, 0xC1, 0xC0, 0, 0, 0]
    assert all(tiles[x, 160] == 0 for x in COLUMNS if x >= 832)
    return controls, tiles


def geometric_heads(tiles):
    leaders, counts = {}, Counter()
    for launch, speed_class, hold in product(LAUNCHES, (25, 16, 0), range(1, 36)):
        counts["profiles"] += 1
        for age, (y, vy, force, fraction, up, down, state) in enumerate(setup.arcade(speed_class, hold), 1):
            counts["vertical_updates"] += 1
            date = launch + age - 1
            if date > LAST_RESET or vy >= 0:
                break
            if date < FIRST_HEAD or y % 16 < 4 or (y + 18) & ~15 != 144:
                continue
            raw_cap = 40 if speed_class == 25 else 24
            right = setup.START_X + 40 * (launch - FIRST - 1) + raw_cap * age
            if right < 856 * TICKS:
                continue
            eastmost_x = min(right, 904 * TICKS - 1)
            assert tiles[(eastmost_x // 16 + 8) & ~15, 144] in STRIP
            counts["head_windows"] += 1
            row = dict(date=date, launch=launch, speed_class=speed_class, hold=hold, age=age, y=y, vy=vy,
                       y_force=force, fraction=fraction, up=up, down=down, state=state, cap_x=eastmost_x / TICKS)
            if date not in leaders or row["y"] < leaders[date]["y"]:
                leaders[date] = row
    return dict(counts=counts, earliest=leaders[min(leaders)] if leaders else None, by_frame=leaders)


def scout_config():
    seen, trials = set(), []
    for launch, hold, prep, brake in product(LAUNCHES, HOLDS, (RB, LB), ("none", "early", "late")):
        pads = dict.fromkeys(range(FIRST + 1, LAST + 1), RB)
        if launch - 1 > FIRST:
            pads[launch - 1] = prep
        if brake != "none":
            start = launch + 2 if brake == "early" else max(6939, launch + 5)
            length = 3 if brake == "early" else 5
            for date in range(start, start + length):
                pads[date] = LB
        for date in range(launch, launch + hold):
            pads[date] = pads[date][:-1] + "A"
        signature = tuple(pads.values())
        if signature in seen:
            continue
        seen.add(signature)
        edits = []
        date = FIRST + 1
        for mask, group in groupby(signature):
            length = sum(1 for _ in group)
            edits.append(dict(frame=date, length=length, buttons=mask))
            date += length
        episode = f"j{launch}-h{hold}-p{int(prep == LB)}-{brake}"
        trials.append(dict(id=episode, edits=edits))
    milestones = [geo.event("block-bump", FIRST_HEAD, LAST_RESET, {"0x0784": 16})]
    config = geo.job(FIRST, LAST, trials, milestones, FIRST)
    assert len(trials) <= 720 and config["limits"]["max_emulated_frames"] <= 52_000
    return config


def run_scout():
    assert geo.digest(geo.MOVIE) == geo.MOVIE_SHA
    assert geometric_heads(controls_and_tiles()[1])["earliest"] is not None
    OUT.mkdir(exist_ok=True)
    config = OUT / "scout.json"
    config.write_text(json.dumps(scout_config(), indent=2) + "\n")
    subprocess.run([sys.executable, "scripts/try_inputs_v2.py", "--movie", str(geo.MOVIE), "--config", str(config),
                    "--out", str(OUT / "scout-001"), "--timeout", "150"], cwd=ROOT, check=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("geometry", "scout"))
    stage = parser.parse_args().stage
    if stage == "scout":
        run_scout()
    else:
        controls, tiles = controls_and_tiles()
        print(json.dumps(dict(controls=controls, geometry=geometric_heads(tiles)), indent=2))


if __name__ == "__main__":
    main()
