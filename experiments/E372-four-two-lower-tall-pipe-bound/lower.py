#!/usr/bin/env python3
"""Check the west-side first Y96 support bound using retained evidence."""

import csv
import json
from pathlib import Path
import re
import sys


ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "experiments/E320-four-two-fast-release-source"))
import carry


SOURCE = ROOT / "external/smb1-disassembly/src/prg.asm"
GEOMETRY = ROOT / "experiments/E042-top-clip-force-phase/ordinary-second-pipe/evidence/geometry.csv"
PREFIXES = {
    "clean": ("E326-four-two-early-near-pipe-rebound", "E326", "earlier-ledge"),
    "lower": ("E328-four-two-deep-tall-pipe-foot", "E328", "deep-foot"),
    "upper": ("E327-four-two-earlier-tall-pipe-body", "E327", "early-body"),
}
PIPE_X = 1248
PIXEL = 16


def table(source, label):
    body = source.split(f"\n{label}:\n", 1)[1].split("\n\n", 1)[0]
    return tuple(
        int(value, 16)
        for line in body.splitlines()
        if line.lstrip().startswith(".db ")
        for value in re.findall(r"\$([0-9a-fA-F]{2})", line.split(";", 1)[0])
    )


def read_geometry():
    with GEOMETRY.open(newline="") as stream:
        return {
            (int(row["x"]), int(row["y"])): (int(row["address"]), int(row["metatile"]))
            for row in csv.DictReader(stream)
            if row["frame"] == "7082"
        }


def probe(geometry, x, y):
    return geometry[x & ~15, y & ~15][1]


def sample_hooks(folder, key, frames):
    with (folder / "hooks.csv").open(newline="") as stream:
        return {
            int(row["frame"]): {column: int(value) for column, value in row.items() if column != "site"}
            for row in csv.DictReader(stream)
            if row["site"] == key and int(row["frame"]) in frames
        }


def control(boxes, geometry):
    evidence, samples, folders = {}, {}, {}
    for label, (experiment, directory, name) in PREFIXES.items():
        movie = ROOT / "experiments" / experiment / "candidates" / f"{name}.fm2"
        folder = carry.LOCAL / directory / f"fceux-{name}-001"
        samples[label], digest = carry.pin_samples(movie, folder)
        evidence[label] = dict(movie_sha256=carry.digest(movie), trace_sha256=digest)
        folders[label] = folder

    seed = samples["clean"][7079]
    assert seed == samples["lower"][7079] == samples["upper"][7079]
    assert (carry.x16(seed), seed[0xCE], seed[0x57], carry.camera(seed)) == (19289, 112, 40, 1093)
    assert seed[0x1D] == 0 and seed[0x754] == 1
    inspected = [
        (x, y) for x in (1216, 1232, 1248, 1264, 1280)
        for y in range(80, 145, 16)
    ]
    for frame in range(7092, 7097):
        assert all(samples["lower"][frame][addr] == value for addr, value in
                   (geometry[cell] for cell in inspected))
    assert all(seed[addr] == value for addr, value in (geometry[cell] for cell in inspected))
    evidence["loaded_tiles"] = len(inspected)

    e328 = carry.load(ROOT / "experiments" / PREFIXES["lower"][0] / "evidence.json")["verification"]
    assert evidence["lower"]["movie_sha256"] == e328["sha256"]
    assert evidence["lower"]["trace_sha256"] == e328["trace_sha256"]
    evidence["lower"]["hooks_sha256"] = carry.digest(folders["lower"] / "hooks.csv")
    assert evidence["lower"]["hooks_sha256"] == e328["hooks_sha256"]

    lower_frames = tuple(range(7092, 7097))
    for label, frames in (("lower", lower_frames), ("upper", (7100,))):
        hooks = sample_hooks(folders[label], "foot_check", frames)
        side_hooks = sample_hooks(folders[label], "side_check", frames)
        assert tuple(hooks) == frames
        observations = []
        for frame, foot in hooks.items():
            x = foot["x_page"] * 256 + foot["x"]
            x16 = x * PIXEL + foot["x_sub"] // PIXEL
            y = foot["y"]
            left, right = (
                probe(geometry, x + dx, y + dy)
                for dx, dy in zip(boxes["feet_x"], boxes["feet_y"])
            )
            assert (foot["cpu_a"], foot["s1"], foot["s0"], foot["s4"]) == (
                left or right, left, right, y % 16
            )
            assert foot["y_speed"] < 0x80
            if y % 16 >= 5:
                assert frame not in side_hooks
                east = foot["moving"] == 2
                ground_y = y
            else:
                ground_y = y & ~15
                side_x = tuple(
                    probe(geometry, x + dx, ground_y + dy)
                    for dx, dy in zip(boxes["sides_x"], boxes["sides_y"])
                )
                assert any(side_x)
                east = bool(side_x[0])
                assert side_hooks[frame]["cpu_a"] == (side_x[0] or side_x[1])
                assert side_hooks[frame]["y"] == ground_y
            correction = PIXEL if east else -PIXEL
            speed = carry.signed(foot["speed"])
            assert speed * correction <= 0
            saved = samples[label][frame]
            expected_x = x16 + correction
            assert (carry.x16(saved), saved[0xCE], saved[0x57], saved[0x785]) == (expected_x, ground_y, 0, 16)
            observations.append(dict(frame=frame, pre_x=x16 / PIXEL, post_x=expected_x / PIXEL,
                                     pre_y=y, post_y=ground_y, feet=[left, right]))
        evidence[label]["foot_checks"] = observations
    assert [row["post_x"] for row in evidence["lower"]["foot_checks"]] == [
        1236.4375, 1237.375, 1238.375, 1239.375, 1238.375
    ]
    assert evidence["upper"]["foot_checks"][-1]["post_y"] == 80
    return evidence


def main():
    source = SOURCE.read_text()
    source_hash = carry.digest(SOURCE)
    assert source_hash == "01045d7224bf75aea8012047d2cc58505366c0e717b687fda1b1c1a84488a137"
    small = table(source, "BlockBufferAdderData")[2]
    offset_x = table(source, "BlockBuffer_X_Adder")
    offset_y = table(source, "BlockBuffer_Y_Adder")
    boxes = {
        "feet_x": offset_x[small + 1:small + 3], "feet_y": offset_y[small + 1:small + 3],
        "sides_x": offset_x[small + 3:small + 7:2], "sides_y": offset_y[small + 3:small + 7:2],
    }
    assert boxes == {"feet_x": (3, 12), "feet_y": (32, 32), "sides_x": (2, 13), "sides_y": (24, 24)}
    geometry = read_geometry()
    evidence = control(boxes, geometry)

    cap = table(source, "MaxRightXSpdData")[0]
    max_friction = 2 * max(table(source, "FrictionData"))
    raw_gain = (max_friction + 255) // 256
    fall = min(table(source, "FallMForceData")[:5])
    assert (cap, raw_gain, fall) == (40, 2, 96)
    right_side = PIPE_X - boxes["sides_x"][1]
    right_foot = PIPE_X - boxes["feet_x"][1]
    inward_side = PIPE_X - boxes["sides_x"][0]
    assert (right_side, right_foot, inward_side) == (1235, 1236, 1246)
    for y in range(72, 101):
        assert probe(geometry, right_side - 1 + boxes["sides_x"][1], y + 24) == 0
        assert probe(geometry, right_side + boxes["sides_x"][1], y + 24) != 0
        assert probe(geometry, inward_side - 1 + boxes["sides_x"][0], y + 24) == 0
        assert probe(geometry, inward_side + boxes["sides_x"][0], y + 24) != 0
    for y in range(80, 101):
        assert probe(geometry, right_foot - 1 + boxes["feet_x"][1], y + 32) == 0
        assert probe(geometry, right_foot + boxes["feet_x"][1], y + 32) == 0x14

    y, position_force, speed_force = 85, 0, 0
    heights = [y]
    for _ in range(31):
        position_force += speed_force
        advance, position_force = divmod(position_force, 256)
        y += advance
        speed_force += fall
        heights.append(y)
        if y >= 96:
            break
    assert heights == [85, 85, 85, 86, 87, 88, 90, 92, 95, 98]
    assert speed_force // 256 < 4  # The favorable recurrence never reaches the dry fall cap.
    deep_samples = len(heights) - 1

    after_first_side = right_side * PIXEL - 1 + cap - PIXEL
    before_normal_side = after_first_side + deep_samples * PIXEL + raw_gain
    # One missed deep sample followed by a reset leaves at most seven more.
    after_reentry = right_foot * PIXEL - 1 + cap - PIXEL
    withdrawn_bound = after_reentry + (deep_samples - 2) * PIXEL + raw_gain
    first_reentry_at_landing = right_foot * PIXEL - 1 + cap
    assert max(withdrawn_bound, first_reentry_at_landing) < before_normal_side
    deficit = inward_side * PIXEL - before_normal_side
    assert deficit == 7

    print(json.dumps(dict(
        source_sha256=source_hash, geometry_sha256=carry.digest(GEOMETRY),
        controls=evidence, probe_offsets=boxes, falling_force=fall, heights=heights,
        cap=cap, maximum_raw_acceleration=raw_gain, deep_samples=deep_samples,
        right_side=right_side, right_foot=right_foot, inward_side=inward_side,
        before_first_inward_x=after_first_side / PIXEL,
        before_first_shallow_side_x=before_normal_side / PIXEL,
        withdrawal_x_bound=withdrawn_bound / PIXEL,
        first_reentry_at_landing_x_bound=first_reentry_at_landing / PIXEL,
        deficit_sixteenths=deficit,
    ), indent=2))


if __name__ == "__main__":
    main()
