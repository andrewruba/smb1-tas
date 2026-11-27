#!/usr/bin/env python3
"""Check a scoped source bound against retained evidence; never emulate."""
import argparse
import csv
import hashlib
import json
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
TRACE = "local/experiments/E059/fceux-right-001/trace.csv"
PINS = [
    "external/smb1-disassembly/src/prg.asm",
    "external/smb1-disassembly/src/ram.asm",
    TRACE,
    "local/experiments/E059/fceux-right-001/start.json",
    "local/experiments/E059/fceux-right-001/complete.json",
    "local/experiments/E059/fceux-right-001/sequence.csv",
    "experiments/E059-shallow-shell/candidates/shallow-right194-cannon.fm2",
    "experiments/E059-shallow-shell/verify.lua",
]


def table(source, label):
    line = source.split(label + ":", 1)[1].split(".db", 1)[1].splitlines()[0]
    return [int(x, 16) for x in re.findall(r"\$([0-9a-f]{2})", line)]


def derive():
    source = (ROOT / PINS[0]).read_text()
    jump = table(source, "JumpMForceData")[4]
    fall = table(source, "FallMForceData")[4]
    vy = table(source, "PlayerYSpdData")[4] - 256
    frac = table(source, "InitMForceData")[4]
    assert (jump, fall, vy, frac) == (40, 144, -5, 0)
    y, dummy, vertical = 176, 0, []
    # InitJS clears force/dummy. ImposeGravity moves first, then adds force.
    # One A update, then release: DiffToHaltJump=1 permits fall force on j=2.
    for j in range(1, 22):
        carry, dummy = divmod(dummy + frac, 256)
        y += vy + carry
        carry, frac = divmod(frac + (jump if j == 1 else fall), 256)
        vy += carry
        if vy >= 4 and frac >= 128:
            vy, frac = 4, 0
        vertical.append({"jump_update": j, "y": y, "vy_after": vy,
                         "force_fraction_after": frac, "position_fraction_after": dummy})
    assert [r["y"] for r in vertical[:7]] == [171, 166, 161, 158, 155, 152, 150]
    assert [r["y"] for r in vertical[-2:]] == [173, 177]

    with (ROOT / TRACE).open() as f:
        trace = {int(r["frame"]): (int(r["owner"]), bytes.fromhex(r["ram_hex"]))
                 for r in csv.DictReader(f)}
    selected = []
    for frame in [12091, 12106, 12107, 12122, 12123, 12124, 12125, 12147]:
        owner, a = trace[frame]
        assert owner == frame and len(a) == 2048
        camera = a[0x71a] * 256 + a[0x71c]
        selected.append({"completed_frame": frame,
                         "mario_x": a[0x6d] * 256 + a[0x86] + a[0x400] / 256,
                         "mario_y": a[0xce], "mario_state": a[0x1d],
                         "mario_raw_vx": a[0x57], "counter": a[9],
                         "shell_x_after": a[0x72] * 256 + a[0x8b] + a[0x405] / 256,
                         "shell_y": a[0xd3], "shell_state": a[0x22],
                         "shell_box_left_world": camera + a[0x4c0],
                         "shell_box_right_world": camera + a[0x4c2],
                         "shell_box_top": a[0x4c1], "shell_box_bottom": a[0x4c3]})
    by_frame = {r["completed_frame"]: r for r in selected}
    assert by_frame[12123]["shell_x_after"] == 2780.5
    assert by_frame[12123]["shell_box_left_world"] == 2779
    assert by_frame[12124]["shell_x_after"] == 2783.5
    assert by_frame[12124]["shell_box_left_world"] == 2782
    assert by_frame[12124]["mario_y"] == 176
    assert by_frame[12147]["mario_y"] == 144
    a = trace[12107][1]
    terrain = {}
    for x in [2768, 2784, 2800, 2816, 2832, 2848, 2864]:
        base = (0x5d0 if (x // 256) & 1 else 0x500) + (x % 256) // 16
        terrain[str(x)] = [[32 + i * 16, a[base + i * 16]]
                           for i in range(13) if a[base + i * 16]]
    assert terrain["2800"] == [[176, 100], [192, 101], [208, 84], [224, 84]]
    assert not terrain["2784"]

    scenarios = []
    for launch_offset, label in [(0, "A on kick update"), (1, "ground kick, A next update"),
                                 (2, "descending kick, land then A")]:
        eligible = next(r for r in vertical if r["y"] >= 171
                        and r["vy_after"] > 0
                        and (launch_offset + r["jump_update"] - 1) % 2 == 0)
        t = launch_offset + eligible["jump_update"] - 1
        # Collision uses the enemy's pre-movement box. At K+t its X is S+3t.
        min_player_integer_x = 2777 + 3 * t + 2 - 13 - (5 * t // 2)
        # j=6 has Y152 and side sample176; j=7 is the first to clear the cannon.
        last_unsafe_t = launch_offset + 5
        safe_x_exclusive = 2787 - 2.5 * last_unsafe_t
        assert safe_x_exclusive < min_player_integer_x
        scenarios.append({"case": label, "first_jump_offset_from_kick": launch_offset,
                          "first_eligible_recontact_offset": t,
                          "recontact_y": eligible["y"],
                          "minimum_kick_player_integer_x_for_overlap": min_player_integer_x,
                          "cannon_safe_kick_player_x_exclusive_upper_bound": safe_x_exclusive})

    complete = json.loads((ROOT / PINS[4]).read_text())
    assert complete["actual_completed_frames"] == complete["end_counter"] == 12160
    assert complete["yield_calls"] == 12161 and complete["before_callbacks"] == 12160
    with (ROOT / PINS[5]).open() as f:
        first_return = next(r for r in csv.DictReader(f) if r["kind"] == "yield_return")
    assert first_return["emulator_counter"] == "0"
    return {
        "scope": "Ordinary full-speed near-equal-X right kickoff and one short hop at the X2800 cannon only",
        "pins_sha256": {p: hashlib.sha256((ROOT / p).read_bytes()).hexdigest() for p in PINS},
        "frame_convention": {"completed_frames": 12160, "yield_calls": 12161,
                             "first_yield_return_completed_counter": 0,
                             "kick_frame_symbol": "K is the completed update containing the kick",
                             "collision_gap_at_K_plus_t": "D + 0.5*t, before the enemy's movement",
                             "post_update_gap_at_K_plus_t": "D + 3 + 0.5*t"},
        "ram_addresses_hex": {"player_x": "006d/0086/0400", "player_y": "00b5/00ce",
                              "player_vy": "009f", "player_vertical_fraction": "0433/0416",
                              "enemy4_x": "0072/008b/0405", "enemy4_y": "00ba/00d3",
                              "player_box": "04ac..04af", "enemy4_box": "04c0..04c3"},
        "retained_fceux_checkpoints": selected,
        "terrain_from_fceux_frame12107": terrain,
        "one_frame_A_full_speed_jump": vertical,
        "optimistic_full_speed_cases": scenarios,
        "assumptions": ["Small Mario, ordinary dry jumping, full 2.5px/update player progress granted",
                        "Shell starts X2777.5/Y194, state4; kick produces ordinary right state0x84 at3px/update",
                        "Unpaused engine8; no other actor, injury, growth, terrain change or position writer",
                        "A one-update hold gives the earliest ordinary return; longer holds do not improve the bound",
                        "Integer collision probes are used; subpixel equality is not assumed",
                        "This is a source counterfactual, not an executed full-speed setup or global transport impossibility"],
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--write", action="store_true", help="write this audit's derived facts only")
    args = parser.parse_args()
    actual = derive()
    path = HERE / "facts.json"
    if args.write:
        path.write_text(json.dumps(actual, indent=2) + "\n")
    else:
        assert json.loads(path.read_text()) == actual, "Audit facts or pinned evidence changed"
    print("Verified 8 pins, 8 FCEUX checkpoints, 21 jump updates and 3 scoped cannon bounds; no emulation.")


if __name__ == "__main__":
    main()
