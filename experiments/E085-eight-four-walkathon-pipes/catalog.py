#!/usr/bin/env python3
"""Compare observed room elapsed times and same-offset route checkpoints."""
import csv
from hashlib import sha256
import json

from replay import CASES, ROOT


LOCAL = ROOT / "local/experiments/E085"
ROOMS = (
    ("first", 3, 40, 3), ("second", 3, 1848, 3), ("fish", 3, 3128, 3),
    ("water", 0, 56, 2), ("final", 3, 4152, None),
)


def x(row):
    return row["x_page"] * 256 + row["x"]


def pose(row):
    return dict(frame=row["frame"], x=x(row) + row["x_sub"] / 256,
                y=row["y"], state=row["state"], engine=row["engine"],
                x_speed=row["x_speed"] if row["x_speed"] < 128 else row["x_speed"] - 256,
                y_speed=row["y_speed"] if row["y_speed"] < 128 else row["y_speed"] - 256,
                camera=row["camera_page"] * 256 + row["camera_x"],
                destination=[row["area_pointer"], row["entrance_page"]], pad=row["saved_pad"])


def playable(row, level):
    return (row["world"], row["level"], row["mode"], row["task"], row["engine"]) == (7, level, 1, 3, 8)


def catalog(case):
    out = LOCAL / f"{case}-001"
    _, expected_hash, start, end = CASES[case]
    validation = json.loads((out / "validation.json").read_text())
    assert validation["status"] == "complete" and validation["hashes"]["movie"] == expected_hash
    trace = out / "trace.csv"
    assert sha256(trace.read_bytes()).hexdigest() == validation["trace_sha256"]
    with trace.open() as stream:
        rows = {int(row["frame"]): {key: int(value) for key, value in row.items()}
                for row in csv.DictReader(stream)}
    assert list(rows) == list(range(start, end + 1))
    control = {}
    previous = start
    for name, area_type, room_x, _ in ROOMS:
        ready = next(frame for frame, row in rows.items()
                     if frame > previous and playable(row, 3)
                     and (row["area_type"], x(row)) == (area_type, room_x))
        control[name] = ready
        previous = ready
    rooms = {}
    for (name, _, _, engine), (next_name, _, _, _) in zip(ROOMS, ROOMS[1:]):
        ready = control[name]
        latch = next(frame for frame in range(ready + 1, control[next_name])
                     if rows[frame]["engine"] == engine and playable(rows[frame - 1], 3))
        rooms[name] = dict(start=ready, pipe=pose(rows[latch]), previous_frame=pose(rows[latch - 1]),
                           elapsed_to_latch=latch - ready,
                           latch_to_next_playable=control[next_name] - latch,
                           elapsed_to_next_playable=control[next_name] - ready)
    eight_two = next(frame for frame, row in rows.items() if playable(row, 1))
    eight_three = next(frame for frame, row in rows.items() if playable(row, 2))
    gap = {}
    for coordinate in (2400, 2450, 2500, 2800, 3300):
        crossing = next(row for row in rows.values() if playable(row, 1) and x(row) >= coordinate)
        gap[coordinate] = dict(relative_frame=crossing["frame"] - eight_two, **pose(crossing))

    return rows, control, dict(
        original_movie_sha256=expected_hash, trace_sha256=validation["trace_sha256"],
        control=control, rooms=rooms, internal_axe=validation["internal_victory"],
        eight_two=dict(first_control=eight_two, next_control=eight_three,
                       elapsed=eight_three - eight_two, crossings=gap),
    )


def main():
    samples = {case: catalog(case) for case in CASES}
    r000, old, new = (samples[case][2] for case in CASES)
    assert r000["control"] == dict(first=15223, second=15917, fish=16354, water=16719, final=17589)
    assert [entry["internal_axe"] for entry in (r000, old, new)] == [17867, 24471, 24428]
    assert old["eight_two"]["elapsed"] - new["eight_two"]["elapsed"] == 21
    for name, timing in (("first", (1045, 1044)), ("second", (591, 590)), ("fish", (472, 472))):
        assert tuple(entry["rooms"][name]["elapsed_to_next_playable"]
                     for entry in (old, new)) == timing
        assert all(entry["rooms"][name]["latch_to_next_playable"] == 170
                   for entry in (r000, old, new))
    paired = {}
    for room, offsets in (("first", (700, 720, 760, 780, 800, 820, 868, 873, 874)),
                          ("second", (22, 23, 24, 31, 391, 392, 393, 394, 397, 398,
                                      403, 407, 419, 420))):
        paired[room] = {
            offset: {case: pose(rows[control[room] + offset])
                     for case, (rows, control, _) in samples.items() if case != "r000"}
            for offset in offsets
        }
    print(json.dumps({"observations": {key: value[2] for key, value in samples.items()},
                      "walkathon_same_elapsed_checkpoints": paired}, indent=2))


if __name__ == "__main__":
    main()
