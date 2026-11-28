#!/usr/bin/env python3
"""Bound the same pipe-edge push in the final dry stock NES room."""

import json
import sys

from geometry import E025, ROOT, digest, rows

sys.path.insert(0, str(ROOT / "experiments/E127-one-one-flag-contact-model"))
from screen import move_y  # noqa: E402


FIRST, CAP_FRAME, LAST_BEFORE_EAST = 17589, 17621, 17612
FIRST_EAST_CORRECTION = LAST_BEFORE_EAST + 2
UNIT, CAP = 16, 40
START_X = 4152 * UNIT


def collect():
    evidence = ROOT / "experiments/E108-eight-four-final-acceleration-bound/evidence.json"
    envelope = json.loads(evidence.read_text())
    frames = {row["frame"]: row for row in envelope["frames"]}
    assert envelope["ticks_per_pixel"] == UNIT
    assert frames[LAST_BEFORE_EAST]["x_bound_ticks"] == 66754
    columns = E025 / "columns.csv"
    assert digest(columns) == envelope["axe_tile"]["columns_sha256"]
    tiles = {int(row["world_column"]) * 16: bytes.fromhex(row["tiles_hex"]) for row in rows(columns)
             if row["visit"] == "18" and 256 <= int(row["world_column"]) <= 265}
    assert set(tiles) == set(range(4096, 4256, 16))
    assert tiles[4144][9] == 0x12 and tiles[4160][9] == 0x13
    assert all(not any(values[1:9]) for values in tiles.values())
    assert all(values[0] == 0x62 and values[11] != 0 for values in tiles.values())
    assert all(values[9] == 0 for x, values in tiles.items() if x not in (4144, 4160))

    # Even pairing the fastest dry jump with the weakest upward force,
    # a launch at Y144 cannot reach the ceiling's small side probes.
    pose = (144, -5, 0, 0)
    minimum_y = pose[0]
    for _ in range(CAP_FRAME - FIRST):
        pose = move_y(*pose, 30)
        minimum_y = min(minimum_y, pose[0])
    assert minimum_y > 23

    east_x = 4176 - 3
    assert frames[LAST_BEFORE_EAST]["x_bound_ticks"] < east_x * UNIT
    assert (CAP_FRAME - FIRST_EAST_CORRECTION) * 2 <= UNIT
    first_pushed = east_x * UNIT + UNIT - 1 + UNIT
    east_best = first_pushed + (CAP_FRAME - FIRST_EAST_CORRECTION) * UNIT

    west_x = (4144 - 12) * UNIT - 1
    west_updates = (START_X - west_x + CAP - 1) // CAP
    west_best = west_x + (CAP_FRAME - FIRST - west_updates) * CAP
    stock = frames[CAP_FRAME]["baseline_x_ticks"]
    assert east_best < stock and west_best < stock
    return dict(movement_envelope_sha256=digest(evidence), columns_sha256=digest(columns),
                fastest_hypothetical_jump_minimum_y=minimum_y, first_east_correction=FIRST_EAST_CORRECTION,
                east_most_advanced_at_cap_frame=east_best / UNIT,
                west_most_advanced_at_cap_frame=west_best / UNIT, r000_at_cap_frame=stock / UNIT)


if __name__ == "__main__":
    print(json.dumps(collect(), indent=2))
