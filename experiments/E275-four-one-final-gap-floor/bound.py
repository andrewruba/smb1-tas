#!/usr/bin/env python3
"""Check the first ordinary lower landing at the far 4-1 gap lip."""

import json

import gap


FOOT = 3060 * 16
INSIDE = 3070 * 16
FULL_STEP = 40
INVALID_STEP = FULL_STEP - 16
SOURCE = gap.ROOT / "external/smb1-disassembly/src/prg.asm"


def drop(y, vy, force, fraction, gravity):
    whole, fraction = divmod(fraction + force, 256)
    y += vy + whole
    step, force = divmod(force + gravity, 256)
    vy += step
    if vy >= 4 and force >= 128:
        vy, force = 4, 0
    return y, vy, force, fraction


def vertical_ranges(gravity):
    shallow = []
    for fraction in range(256):
        current = 176, 0, 0, fraction
        heights = []
        while current[0] < 192:
            current = drop(*current, gravity)
            heights.append(current[0])
        shallow.append(heights)
    terminal = []
    for start in range(177, 181):
        heights = list(range(start, 196, 4))
        terminal.append(heights[:next(i for i, y in enumerate(heights) if y >= 192) + 1])
    return {"step_off": shallow, "terminal": terminal}


def compare(name, stock, gravity):
    checked = 0
    for _, samples in gap.observed(name, stock):
        for frame, before in samples.items():
            after = samples.get(frame + 1)
            if after is None:
                break
            p, q = gap.pose(frame, before), gap.pose(frame + 1, after)
            if (not 3040 <= p["x"] < 3061 or not 176 <= p["y"] <= 202
                    or not 176 <= q["y"] <= 206 or p["state"] == 0 or q["state"] == 0
                    or p["high"] != 1 or q["high"] != 1 or p["engine"] != 8 or q["engine"] != 8
                    or p["vy"] < 0 or q["vy"] < 0):
                continue
            assert before[0x70A] == after[0x70A] == gravity
            expected = drop(p["y"], p["vy"], p["y_force"], p["y_fraction"], gravity)
            assert expected == (q["y"], q["vy"], q["y_force"], q["y_fraction"]), (name, frame)
            checked += 1
    assert checked
    return checked


def report():
    stock, _ = gap.references()
    gravity = stock[5209][0x70A]
    assert gravity == 144
    arms = {}
    for name, paths in vertical_ranges(gravity).items():
        invalid = [sum(181 <= y < 192 for y in heights) for heights in paths]
        bound = FOOT - 1 + max(invalid) * INVALID_STEP + FULL_STEP
        assert all(192 <= heights[-1] <= 195 for heights in paths)
        arms[name] = dict(phases=len(paths), distinct_height_paths=len({tuple(ys) for ys in paths}),
                          invalid_foot_updates=max(invalid), max_x_at_lower_contact=bound / 16,
                          short_of_left_side_probe=(INSIDE - bound) / 16)
    assert all(row["short_of_left_side_probe"] > 0 for row in arms.values())
    assert FOOT - 1 + FULL_STEP < INSIDE
    validated = {name: compare(name, stock, gravity) for name in ("drop", "return")}
    return dict(source_sha256=gap.digest(SOURCE), fall_force=gravity, validation_updates=validated,
                last_pre_band_x=(FOOT - 1) / 16, right_foot_x=FOOT / 16, inside_side_probe=INSIDE / 16,
                max_x_after_missing_first_lower_landing=(FOOT - 1 + FULL_STEP) / 16, arms=arms)


if __name__ == "__main__":
    print(json.dumps(report(), indent=2))
