#!/usr/bin/env python3
"""Compare saved FCEUX observations of the first 8-4 lava crossing."""

import csv
from hashlib import sha256
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
TRACES = {
    "r000": ("local/experiments/E085/r000-001/trace.csv",
             "75759d0e0d79149176729c11f512d7e0ccff705213e44e91c06074b28c444c60"),
    "older": ("local/experiments/E085/older-001/trace.csv",
              "b075b8c70f14dd64ed3ef3e6cb829df4df92f51d2a0b4f4bef519db6f77f56aa"),
    "newer": ("local/experiments/E085/newer-001/trace.csv",
              "cff9cafba1c8f27c43b22bb8170f9a4dc5d0be7043e82fa00e45799f5ec3334c"),
    "direct": ("local/experiments/E076/direct-shore-fceux-001/trace.csv",
               "95660b08f88fcdf75f784522dd59498ee288c5bcf4cafb598abc0e78749d346b"),
}
COLUMNS = ("local/experiments/E025/fresh-r000-001/columns.csv",
           "4309d466ed8784a2ca0293f1207937f4bf533fc9ac98ec90146a87bcc3a8b477")
DIRECT_EVIDENCE = ("experiments/E076-eight-four-shore-jump/evidence.json",
                   "0b165e8ef78b1e5575dc5c9da71eb2a871e11eebe6667e36f1bbba50a872f34f")
SOURCE = ("external/smb1-disassembly/src/prg.asm",
          "01045d7224bf75aea8012047d2cc58505366c0e717b687fda1b1c1a84488a137")


def pinned_file(item):
    path, digest = item
    source = ROOT / path
    assert sha256(source.read_bytes()).hexdigest() == digest, path
    return source


def rows(item):
    with pinned_file(item).open(newline="") as stream:
        return [{key: int(value) for key, value in row.items()}
                for row in csv.DictReader(stream)]


def x(row):
    return row["x_page"] * 256 + row["x"] + row["x_sub"] / 256


def camera(row):
    return row["camera_page"] * 256 + row["camera_x"]


def playable(row):
    return tuple(row[key] for key in ("world", "level", "mode", "task", "area_type", "engine")) == (
        7, 3, 1, 3, 3, 8)


def describe(row, start):
    speed = row["x_speed"]
    return {"frame": row["frame"], "elapsed": row["frame"] - start,
            "x": x(row), "y": row["y"], "camera": camera(row),
            "raw_speed": speed if speed < 128 else speed - 256,
            "cached_speed": row.get("x_absolute"),
            "ground_state": row.get("state"), "side_timer": row.get("side_timer"),
            "destination": [row["area_pointer"], row["entrance_page"]]}


def route(item, direct):
    trace = rows(item)
    start = next(row["frame"] for row in trace if playable(row) and x(row) == 40)
    control = next(row["frame"] for row in trace if row["frame"] > start and playable(row)
                   and x(row) == 1848 and (row["area_pointer"], row["entrance_page"]) == (229, 7))
    by_frame = {row["frame"]: row for row in trace if start <= row["frame"] <= control}
    latch = next(frame for frame, row in by_frame.items() if row["engine"] == 3)
    approach = [by_frame[frame] for frame in range(start, latch)]
    loop = next(current for previous, current in zip(approach, approach[1:])
                if x(previous) - x(current) > 1000)
    low = next((row for row in approach if 1186 <= x(row) < 1188 and row["y"] == 192
                and row.get("state") == 0 and row["x_speed"] == 0), None)
    shore = next(row for row in approach if 1188 <= x(row) < 1232 and row["y"] == 128
                 and row.get("state", 0) == 0)
    platform = [row for row in approach if 1056 <= x(row) < 1188 and row["y"] == 176
                and row.get("state") == 0]
    carry = []
    for row in platform:
        previous = by_frame[row["frame"] - 1]
        assert previous["x_speed"] == row["x_speed"] in (24, 40)
        residual = x(row) - x(previous) - row["x_speed"] / 16
        if residual:
            carry.append({"frame": row["frame"], "pixels": residual})
    shore_state = describe(shore, start)
    if direct:
        direct_shore = direct["checkpoints"][direct["selected"]][str(shore["frame"])]
        assert (x(shore), shore["y"], shore["x_speed"], direct_shore["pose"]) == (
            direct_shore["x"], direct_shore["y"], direct_shore["speed"], 0)
        shore_state["ground_state"] = direct_shore["pose"]
    return {"first_control": start, "platform_support_updates": len(platform),
            "platform_support_start": describe(platform[0], start) if platform else None,
            "platform_motion_residuals": carry,
            "low_stop": describe(low, start) if low else None,
            "before_low_stop": describe(by_frame[low["frame"] - 1], start) if low else None,
            "after_low_stop": describe(by_frame[low["frame"] + 1], start) if low else None,
            "normal_shore": shore_state, "before_normal_shore": describe(by_frame[shore["frame"] - 1], start),
            "loop": describe(loop, start),
            "elapsed_820": describe(by_frame[start + 820], start) if low else None,
            "before_pipe": describe(by_frame[latch - 1], start),
            "pipe": describe(by_frame[latch], start),
            "second_control": control, "pipe_to_control": control - latch}


def terrain():
    with pinned_file(COLUMNS).open(newline="") as stream:
        relevant = {int(row["world_column"]): bytes.fromhex(row["tiles_hex"])
                    for row in csv.DictReader(stream) if 15600 <= int(row["frame"]) <= 15620
                    and int(row["world_column"]) in (74, 75)}
    return {column: {y: tiles[(y - 32) // 16] for y in range(160, 225, 16)}
            for column, tiles in relevant.items()}


def main():
    direct = json.loads(pinned_file(DIRECT_EVIDENCE).read_text())
    pinned_file(SOURCE)
    observations = {name: route(item, direct if name == "direct" else None)
                    for name, item in TRACES.items()}
    columns = terrain()
    assert columns == {74: dict.fromkeys(range(160, 225, 16), 0),
                       75: dict.fromkeys(range(160, 225, 16), 0x62)}
    assert all(item["pipe_to_control"] == 170 for item in observations.values())
    assert [observations[name]["pipe"]["elapsed"] for name in TRACES] == [524, 875, 874, 524]
    assert [observations[name]["normal_shore"]["elapsed"] for name in TRACES] == [480, 800, 800, 480]
    assert all(observations[name]["low_stop"]["elapsed"] == 776 for name in ("older", "newer"))
    assert observations["newer"]["platform_motion_residuals"] == [{"frame": 21704, "pixels": -1.0}]
    for donor in (observations["older"], observations["newer"]):
        stop = donor["low_stop"]
        assert (stop["x"], stop["y"], stop["camera"], stop["side_timer"]) == (1187, 192, 1076, 16)
        assert donor["before_low_stop"]["x"] + stop["cached_speed"] / 16 == 1188
    original = observations["r000"]
    deadline = original["before_pipe"]["frame"]
    hypothetical_x = (observations["newer"]["low_stop"]["x"]
                      + 2.5 * (deadline - original["normal_shore"]["frame"]) - 1024)
    print(json.dumps({"inputs": dict([*TRACES.values(), COLUMNS, DIRECT_EVIDENCE, SOURCE]),
                      "routes": observations, "shore_tiles": columns,
                      "pipe_frame_gate": deadline, "pipe_x_gate": 276,
                      "capped_projection_from_low_stop": hypothetical_x,
                      "direct_displayed_finish": direct["fceux"]["displayed_finish"]}, indent=2))


if __name__ == "__main__":
    main()
