#!/usr/bin/env python3
"""Check saved 4-2 observations and bound an ordinary post-bridge stop."""

import csv
from hashlib import file_digest
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
GAME_DIR = ROOT / "external/smb1-disassembly/src"
E128 = "experiments/E128-four-two-clip-steering/candidates"
SOURCES = {
    "bridge": ("E218/fceux-transfer-001",
               "experiments/E218-four-two-first-strip-coast/candidates/running-transfer-coast.fm2",
               "7215370a6f8e944edff468b09da4d5e1f6698fec8cf5619b404c5557ae0e52b7",
               "21faf713d30db815989fad4e86128cf4e5c6dcc484a7685b6731ed541bf90e4c"),
    "lift": ("E128/fceux-early-lift-crossing-001", f"{E128}/early-lift-crossing.fm2",
             "5efac827637090e883ade4ed1fce7bd53628594160eb42ad5d0ba632108256e8",
             "40037b00b8d7ab2b86a6f14114d053b16aa600f43f693672f209cd22dcf249cd"),
    "approach": ("E128/fceux-plant-free-approach-001", f"{E128}/plant-free-approach.fm2",
                 "f80bee18caf39e434334713b8d117baa9ebc184c913bf4809daa8c1428b515ae",
                 "e694898d47fc8fbe6f17e845b3bcd17450a4bd3e9f6b77a5756037ee6aab83bf"),
    "latch": ("E128/fceux-zero-scroll-wrong-destination-001", "local/experiments/E128/zero.fm2",
              "8cad43461a49310ca6c84e8dc45949ff82c1250b041844565d68907847f3dc61",
              "ae747e76bea928bf849e2dcbecfc376dfcf7504ca1e2eb1e4c7984c04adecc21"),
}
GAME_SOURCE = {
    "prg.asm": "01045d7224bf75aea8012047d2cc58505366c0e717b687fda1b1c1a84488a137",
    "ram.asm": "c1a7eb70dc551df7a92c03daaad9f0177368a802e34823de39c0f1d3af0ca164",
}
START, GATE, DEADLINE = 6982, 7152, 7160
CAP, MAX_ACCEL, PIXEL = 40, 2, 16
WALK_CAP, MAX_PRE_SKID_SPEED = 24, 10
MOUTH, EARLIER_APPROACH = 1348 * PIXEL, 21386


def digest(path):
    with path.open("rb") as stream:
        return file_digest(stream, "sha256").hexdigest()


def archive(name, toolchain):
    relative, movie, movie_hash, trace_hash = SOURCES[name]
    folder = ROOT / "local/experiments" / relative
    trace = folder / "trace.csv"
    receipt = json.loads((folder / "validation.json").read_text())
    assert receipt["status"] == "complete"
    assert digest(trace) == receipt["trace_sha256"] == trace_hash
    assert digest(ROOT / movie) == receipt["hashes"]["movie"] == movie_hash
    assert receipt["hashes"]["emulator"] == toolchain["fceux"]["binary_sha256"]
    assert receipt["hashes"]["rom"] == toolchain["baseline"]["rom_file_sha256"]
    with trace.open(newline="") as stream:
        frames = {int(row["frame"]): bytes.fromhex(row["ram_hex"]) for row in csv.DictReader(stream)}
    assert list(frames) == list(range(receipt["start_frame"], receipt["end_frame"] + 1))
    assert all(len(ram) == 2048 for ram in frames.values())
    return frames


def x_ticks(ram):
    assert ram[0x400] % PIXEL == 0
    return (256 * ram[0x6D] + ram[0x86]) * PIXEL + ram[0x400] // PIXEL


def camera(ram):
    return 256 * ram[0x71A] + ram[0x71C]


def pose(frame, ram):
    x = x_ticks(ram)
    speed_y = ram[0x9F] if ram[0x9F] < 128 else ram[0x9F] - 256
    return dict(frame=frame, x=x / PIXEL, y=ram[0xCE], y_speed=speed_y,
                raw_speed=ram[0x57], camera=camera(ram), separation=x // PIXEL - camera(ram),
                side_timer=ram[0x785], state=ram[0x1D], engine=ram[0x0E],
                saved_scroll=ram[0x6FF], destination=[ram[0x750], ram[0x751]])


def stop_bounds(start):
    # Greatest forward displacement at each speed after the first reset.
    reachable = {0: 0}
    results = {}
    for frame in range(DEADLINE, START, -1):
        before_stop = start + CAP * (frame - START - 1)
        after_stop = before_stop + CAP - PIXEL
        future = max(reachable.values())
        results[frame] = dict(frame=frame, greatest_after_stop=after_stop / PIXEL,
                              least_after_stop_for_mouth=(MOUTH - future) / PIXEL,
                              greatest_x_on_deadline=(after_stop + future) / PIXEL)
        next_states = {}
        for speed, position in reachable.items():
            running = min(CAP, speed + MAX_ACCEL)
            for new_speed, delta in ((running, running), (0, PIXEL), (0, running - PIXEL)):
                advanced = position + delta
                next_states[new_speed] = max(next_states.get(new_speed, advanced), advanced)
        reachable = next_states
    return results


def tile(ram, x, y):
    assert x % 16 == y % 16 == 0 and 32 <= y <= 224
    page, column = (x >> 8) & 1, (x >> 4) & 15
    return ram[0x500 + page * 0xD0 + (y - 32) + column]


def byte_table(source, label):
    values = []
    for line in source.split(f"\n{label}:\n", 1)[1].splitlines():
        line = line.strip()
        if not line.startswith(".db "):
            break
        values.extend(int(value.strip().removeprefix("$"), 16) for value in line[4:].split(","))
    return values


def main():
    for name, checksum in GAME_SOURCE.items():
        assert digest(GAME_DIR / name) == checksum
    source = (GAME_DIR / "prg.asm").read_text()
    runtime = json.loads((ROOT / "toolchain.json").read_text())
    bridge, lift, approach, latch = (archive(name, runtime) for name in SOURCES)

    start = bridge[START]
    assert (x_ticks(start), camera(start), start[0x57], start[0x700]) == (14653, 784, 40, 40)
    assert (start[0x785], start[0x754], start[0x0E], start[0x74E]) == (0, 1, 8, 2)
    assert all(ram[0x3A1] == 0 and x_ticks(ram) // PIXEL - camera(ram) == 131
               for trace in (lift, approach) for frame, ram in trace.items() if frame >= START)
    assert all(ram[0x12] and ram[0x19] == 0x27 and 256 * ram[0x71] + ram[0x8A] == 940
               for frame, ram in lift.items() if START <= frame <= 7045)
    assert pose(GATE, approach[GATE])["x"] == 1339.6875
    assert (latch[DEADLINE][0x0E], latch[DEADLINE][0x6FF], camera(latch[DEADLINE])) == (3, 0, 1217)
    assert [latch[frame][0x750] for frame in range(DEADLINE - 1, DEADLINE + 2)] == [47, 66, 66]
    assert [latch[frame][0x751] for frame in range(DEADLINE - 1, DEADLINE + 2)] == [0, 8, 8]

    bounds = stop_bounds(x_ticks(start))
    eligible = [frame for frame, row in bounds.items() if row["greatest_x_on_deadline"] * PIXEL >= MOUTH]
    assert sorted(eligible) == list(range(7153, DEADLINE + 1))
    assert bounds[GATE]["greatest_x_on_deadline"] == 1347.8125
    late_position_floor = min(bounds[frame]["least_after_stop_for_mouth"] for frame in eligible)
    assert late_position_floor == 1341 and late_position_floor - 1 + 2 >= 1312
    cap_gate = x_ticks(start) + CAP * (GATE - START)
    cap_deadline = x_ticks(start) + CAP * (DEADLINE - START)
    assert cap_deadline // PIXEL + 13 < 1376
    # Grant the fastest cap drop and skid, then let Mario resume at cap immediately.
    braking_speeds = (*range(WALK_CAP, MAX_PRE_SKID_SPEED - 1, -MAX_ACCEL), 0)
    braking_cost = sum(CAP - speed for speed in braking_speeds)
    east_reset_cost = braking_cost - PIXEL
    assert east_reset_cost == 208 and cap_deadline - east_reset_cost == 21565 < MOUTH

    columns = range(1312, 1376, 16)
    terrain = {y: [tile(approach[GATE], x, y) for x in columns] for y in range(32, 225, 16)}
    assert all(terrain[y] == [0] * 4 for y in range(48, 160, 16))
    assert terrain[32] == [0x52] * 4 and terrain[208] == [0x54] * 4
    assert terrain[160] == [0, 0, 0x10, 0x11]
    assert terrain[176] == terrain[192] == [0, 0, 0x14, 0x15]
    for frame in range(7155, DEADLINE + 1):
        assert all([tile(latch[frame], x, y) for x in columns] == row for y, row in terrain.items())

    small = byte_table(source, "BlockBufferAdderData")[2]
    x_adders = byte_table(source, "BlockBuffer_X_Adder")
    y_adders = byte_table(source, "BlockBuffer_Y_Adder")
    assert x_adders[small + 3:small + 7] == [2, 2, 13, 13]
    assert y_adders[small + 3:small + 7] == [24] * 4
    left, right = x_adders[small + 3], x_adders[small + 5]
    assert x_adders[small + 1:small + 3] == [3, 12] and y_adders[small + 1:small + 3] == [32, 32]
    for y in (160, 176, 192):
        # Kind 2 is tested first. Only air there lets the kind 1 face stop a rightward run.
        west_face = [x for x in range(columns.start, cap_deadline // PIXEL + 1)
                     if tile(approach[GATE], (x + left) & ~15, y) == 0
                     and tile(approach[GATE], (x + right) & ~15, y) != 0]
        assert west_face == list(range(1331, 1342))

    earliest_stop = min(eligible)
    greatest_post_stop_x = west_face[-1] * PIXEL + (PIXEL - 1) - PIXEL
    max_recovery = DEADLINE - earliest_stop
    assert MAX_ACCEL * max_recovery < PIXEL
    best_late_x = greatest_post_stop_x + max_recovery * PIXEL
    assert best_late_x == MOUTH - 1
    actual_approach = approach[GATE]
    assert (actual_approach[0xCE], actual_approach[0x1D], actual_approach[0x57]) == (128, 0, CAP)
    actual_next_cap = x_ticks(actual_approach) + CAP
    actual_next_brake = actual_next_cap - MAX_ACCEL
    assert actual_next_cap == 21475 and actual_next_brake == 21473
    assert actual_next_brake // PIXEL + left == 1344

    evidence = dict(
        sources={name: dict(receipt_folder=f"local/experiments/{source[0]}", movie=source[1],
                            movie_sha256=source[2], trace_sha256=source[3]) for name, source in SOURCES.items()},
        source_sha256=GAME_SOURCE,
        bridge=pose(START, start),
        lift=dict(enemy_id=0x27, enemy_x=940, platform_x_scroll=0,
                  samples=[pose(frame, lift[frame]) for frame in (6982, 7009, 7045)]),
        plant_free=[pose(frame, approach[frame]) for frame in (7003, 7025, 7150, 7152)],
        zero_scroll_wrong_destination=[pose(frame, latch[frame]) for frame in (7159, 7160, 7161)],
        ordinary_approach_frame=GATE, ordinary_approach_x=EARLIER_APPROACH / PIXEL,
        cap_x_at_approach=cap_gate / PIXEL, cap_margin_at_approach=(cap_gate - EARLIER_APPROACH) / PIXEL,
        stop_model=dict(first_stop_frames=[START + 1, DEADLINE], max_raw_speed=CAP,
                        max_raw_acceleration=MAX_ACCEL, deadline_frame=DEADLINE, mouth_x=MOUTH / PIXEL,
                        earliest_optimistic_stop=eligible[-1], greatest_early_stop=bounds[GATE],
                        late_bounds=[bounds[frame] for frame in sorted(eligible)]),
        first_east_reset=dict(cap_x_at_deadline=cap_deadline / PIXEL, braking_speeds=braking_speeds,
                              braking_cost=braking_cost / PIXEL, east_correction=1,
                              net_cost=east_reset_cost / PIXEL,
                              greatest_x_on_deadline=(cap_deadline - east_reset_cost) / PIXEL),
        terrain=dict(frame=GATE, columns=list(columns), rows_by_y=terrain,
                     foot_x_offsets=[3, 12], foot_y_offset=32, lower_side_y_offset=24),
        rising_west_reset=dict(small_player_adder_index=small, side_probe_x_order=[left, right],
                               side_probe_y_offset=24, collision_kind_order=[2, 1],
                               pipe_row_y=[160, 176, 192], pre_stop_integer_x_inclusive=[west_face[0], west_face[-1]],
                               greatest_post_stop_x=greatest_post_stop_x / PIXEL, earliest_possible_stop=earliest_stop,
                               max_updates_after_stop=max_recovery, greatest_x_on_deadline=best_late_x / PIXEL,
                               shortfall=(MOUTH - best_late_x) / PIXEL,
                               e128_next_x_at_cap=actual_next_cap / PIXEL,
                               e128_next_x_after_two_unit_brake=actual_next_brake / PIXEL),
        new_input_histories=0, new_emulator_runs=0,
    )
    print(json.dumps(evidence, indent=2))


if __name__ == "__main__":
    main()
