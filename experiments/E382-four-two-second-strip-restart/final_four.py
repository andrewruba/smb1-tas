#!/usr/bin/env python3
"""Check the four slow walking arcs left by the bounded E382 screen."""

from collections import Counter
from itertools import product
import json

import restart


def probe_columns(offsets):
    return sorted({(x + offset) & ~15 for x, offset in product(range(832, 898), offsets)})


def remaining(first):
    residual = restart.profiles()[first["completed"]:]
    assert first["total"] == first["completed"] + len(residual) == 693
    assert len(residual) == 4
    assert first["interruption"] == dict(reason="transition cap", launch_class=0, launch=6928, a_hold=[29])
    assert [(cls, launch, holds) for cls, launch, _, holds in residual] == [
        (0, 6928, [29]), (0, 6928, [30]), (0, 6928, [31]), (0, 6928, [32, 33, 34, 35])
    ]
    return residual


def check():
    evidence = restart.HERE / "evidence-first.json"
    first = restart.read_json(evidence)["screen"]
    _, tiles = restart.controls_and_terrain()
    geometry = restart.approach.geometry
    start_trace = restart.LOCAL / "E130/fceux-fast-descent-001/trace.csv"
    start = next(bytes.fromhex(row["ram_hex"]) for row in geometry.rows(start_trace) if int(row["frame"]) == 6921)
    for (x, y), tile in tiles.items():
        index = x // 16 % 32
        address = (0x500 if index < 16 else 0x5D0) + index % 16 + y - 32
        assert start[address] == tile, (x, y)
    foot_columns = probe_columns((3, 12))
    side_columns = probe_columns((2, 13))
    counts = Counter(terrain_cells=len(tiles))

    def solid(columns, row):
        values = tuple(tiles[x, row] for x in columns)
        counts["probe_checks"] += len(values)
        assert set(values) <= {0, 0x52, 0x54, 0xC0, 0xC1}
        return any(values)

    result = []
    for cls, launch, arc, holds in remaining(first):
        ascending_sides, descending_sides, deep_feet = [], [], []
        for age, (y, falling) in enumerate(arc):
            counts["vertical_samples"] += 1
            # Independent columns grant any horizontal pose on each update.
            # Ignoring probe priority can only admit more possible contacts.
            if solid(side_columns, (y + 24) & ~15):
                (descending_sides if falling else ascending_sides).append(age + launch)
            if falling and y % 16 >= 5 and solid(foot_columns, (y + 32) & ~15):
                deep_feet.append(age + launch)
        last_ascending = max(ascending_sides)
        first_later = min(descending_sides + deep_feet)
        contact_gap = first_later - last_ascending
        updates = restart.BRIDGE - first_later
        raw_upper = restart.restart(0, updates) - restart.restart(0, updates - 1)
        result.append(dict(launch_class=cls, launch=launch, a_hold=holds,
                           ascending_side_frames=ascending_sides, descending_side_frames=descending_sides,
                           deep_foot_frames=deep_feet, last_ascending_side=last_ascending,
                           first_later_refresh=first_later, contact_gap=contact_gap,
                           continuous_hold_possible=contact_gap <= 15, updates_after_later_reset=updates,
                           raw_at_6982_upper=raw_upper))

    assert counts["vertical_samples"] <= 240 and counts["probe_checks"] <= 20_000
    return dict(first_receipt_sha256=geometry.digest(evidence),
                prg_sha256=geometry.digest(restart.ROOT / "external/smb1-disassembly/src/prg.asm"),
                **counts, profiles=result)


if __name__ == "__main__":
    print(json.dumps(check(), indent=2, sort_keys=True))
