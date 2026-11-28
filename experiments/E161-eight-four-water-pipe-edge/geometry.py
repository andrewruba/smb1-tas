#!/usr/bin/env python3
"""Combine the saved water acceleration bound with the first pipe's terrain."""

import csv
from hashlib import file_digest
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
E032 = ROOT / "experiments/E032-water-prefix-bound/evidence"
E025 = ROOT / "local/experiments/E025/fresh-r000-001"
START, CAPPED, EXIT_CHECK = 16719, 16748, 17414
SUBPIXEL = 16
CAP = 24


def digest(path):
    with path.open("rb") as handle:
        return file_digest(handle, "sha256").hexdigest()


def rows(path):
    with path.open(newline="") as stream:
        yield from csv.DictReader(stream)


def collect():
    early = E032 / "bounds.csv"
    late = E032 / "downstream-audit.json"
    model = json.loads((E032 / "native-model-summary.json").read_text())["model"]
    audit = json.loads(late.read_text())
    assert digest(early) == model["outputs_sha256"]["bounds.csv"]
    columns = E025 / "columns.csv"
    assert digest(columns) == audit["provenance"][str(columns.relative_to(ROOT))]
    tiles = {int(row["world_column"]): bytes.fromhex(row["tiles_hex"]) for row in rows(columns)
             if row["visit"] == "17" and int(row["world_column"]) <= 6}
    assert set(tiles) == set(range(7))
    pipe_row = tiles[3][9], tiles[4][9]
    assert pipe_row == (0x12, 0x13)
    assert all(tiles[2][i] == tiles[5][i] == 0 for i in range(11))
    assert all(value == 0x62 for col in (0, 1) for value in tiles[col])
    assert all(tiles[i][9] == 0x62 for i in (0, 1, 6))

    # Small Mario's feet are X+3 and X+12. To fall from the
    # top, both must leave X48–79 before the landing band.
    east_x = 80 - 3
    west_x16 = (48 - 12) * SUBPIXEL - 1
    early_max = {int(row["frame"]): int(row["upper_x_ticks"]) // SUBPIXEL for row in rows(early)}
    stock_x16 = early_max[CAPPED]
    assert max(early_max[f] for f in range(START + 1, CAPPED + 1)) == stock_x16 == 1213
    assert stock_x16 < east_x * SUBPIXEL
    first_west = (56 * SUBPIXEL - west_x16 + CAP - 1) // CAP
    latest_west_return = west_x16 + (CAPPED - START - first_west) * CAP
    assert latest_west_return < stock_x16
    assert audit["trace_observation"]["updates"] == EXIT_CHECK - CAPPED
    assert audit["trace_observation"]["delta_x_ticks"] == CAP * SUBPIXEL
    deadline_x = (stock_x16 + (EXIT_CHECK - CAPPED) * CAP) / SUBPIXEL
    assert deadline_x == 1074.8125
    return dict(early_bound_sha256=digest(early), downstream_audit_sha256=digest(late),
                columns_sha256=digest(columns), east_departure_x=east_x,
                west_departure_x_max=west_x16 / SUBPIXEL, west_departure_needs_updates=first_west,
                most_advanced_west_return_at_16748=latest_west_return / SUBPIXEL,
                max_x_at_16748=stock_x16 / SUBPIXEL,
                best_x_at_17414=deadline_x, pipe_threshold_x=1075)


if __name__ == "__main__":
    print(json.dumps(collect(), indent=2))
