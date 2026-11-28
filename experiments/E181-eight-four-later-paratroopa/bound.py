#!/usr/bin/env python3
"""Reproduce the room-two Paratroopa timing bound from archived NES observations."""

import csv
from hashlib import file_digest
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
TRACE = "local/experiments/E025/fresh-r000-001/trace.csv"
DONOR = "experiments/E070-second-room-pipe-departure/evidence.json"
ENTRANCE = "experiments/E129-eight-four-raised-side-clearance/entrance-evidence.json"
SHELL = "experiments/E055-alternate-contact-routes/shell-pipe-route/facts.json"
PINS = {
    TRACE: "558082d7de5a2e64159893bd3df96615c9a5f66593e85c964a45489f894a919c",
    DONOR: "b0fc7f2b1b97e3498e795b8effeba31cffd64837d69d312d2b637d4e2b20427c",
    ENTRANCE: "73f8fa499f1f7467beb7a6e16655c499f93109e4a7046ab9d25d02f8d0a57fe9",
    SHELL: "021f50f2bfe359a0b934ce7fedfbe0fe0bae27ca164f3efd69cab290280d81a3",
    "external/smb1-disassembly/src/prg.asm":
        "01045d7224bf75aea8012047d2cc58505366c0e717b687fda1b1c1a84488a137",
}
CAP_SPEED = 2.5
DEADLINE = 16183
SMALL_PLAYER_RIGHT = 13
PARATROOPA_LEFT = 2


def row_values():
    with (ROOT / TRACE).open(newline="") as stream:
        rows = {int(row["frame"]): {key: int(value) for key, value in row.items()}
                for row in csv.DictReader(stream) if 15917 <= int(row["frame"]) <= 16354}
    return rows


def actor(row):
    return {"frame": row["frame"], "x": row["enemy_page2"] * 256 + row["enemy_x2"],
            "y": row["enemy_y2"], "camera": row["camera_page"] * 256 + row["camera_x"]}


def main():
    for name, expected in PINS.items():
        with (ROOT / name).open("rb") as stream:
            assert file_digest(stream, "sha256").hexdigest() == expected, name
    rows = row_values()
    donor = json.loads((ROOT / DONOR).read_text())["minimum_a_comparison"]
    entrance = json.loads((ROOT / ENTRANCE).read_text())
    shell = json.loads((ROOT / SHELL).read_text())
    birth = next(frame for frame, row in rows.items() if row["enemy_flag2"] and row["enemy_id2"] == 14)
    measured = actor(rows[birth])
    assert measured == {"frame": 16112, "x": 2480, "y": 184, "camera": 2181}
    assert (rows[birth]["enemy_speed2"], rows[birth - 1]["enemy_flag2"]) == (248, 0)
    assert (rows[16184]["engine"], rows[16354]["engine"], rows[16354]["x_page"]) == (3, 8, 12)
    assert donor["later_paratroopa"]["mario_vertical_speed"] == -4
    assert shell["later_pair_bound"]["earliest_overlap"] == 16171

    cap_frame = entrance["cap_frame"]
    cap_x = entrance["collision_mask_relaxation"]["x_at_cap_frame"]

    def player_x(frame):
        return cap_x + (frame - cap_frame) * CAP_SPEED

    # At a new camera column, give Mario the shortest scrolling separation and
    # the largest single-update camera movement, even though they do not coincide.
    spawn_camera = measured["x"] - 303
    pre_scroll_x = spawn_camera - 3 + 80
    earliest_spawn = next(frame for frame in range(cap_frame + 1, birth + 1)
                          if player_x(frame - 1) >= pre_scroll_x)

    # Give the enemy movement on its birth update and on the overlap update.
    # Real collision observes the actor before its movement on the latter.
    def enemy_x(frame):
        return int(measured["x"] - 0.5 * (frame - earliest_spawn + 1))

    def overlap(frame):
        return int(player_x(frame)) + SMALL_PLAYER_RIGHT >= enemy_x(frame) + PARATROOPA_LEFT

    first_overlap = next(frame for frame in range(earliest_spawn, DEADLINE + 1) if overlap(frame))
    assert (earliest_spawn, first_overlap) == (16097, 16168)
    apex_y = min(map(int, shell["source_apex_by_dummy_phase"]))
    initial_y = apex_y + 9 - 32
    dry_gravity = 30
    rise_updates = DEADLINE - first_overlap
    y_ticks = initial_y * 256 + sum(-4 * 256 + dry_gravity * update for update in range(rise_updates))
    y_pixel = y_ticks // 256
    assert y_pixel == 70
    print(json.dumps({
        "input_sha256": PINS,
        "observed": {"r000_paratroopa_birth": measured, "r000_pipe_frame": 16184,
                     "r000_fish_room_frame": 16354,
                     "r000_earliest_overlap_on_existing_optimistic_line": 16171,
                     "minimum_a": donor},
        "relaxation": {"player_cap_frame": cap_frame, "player_x_at_cap": cap_x,
                       "player_speed_after_cap": CAP_SPEED,
                       "earliest_camera_for_birth": spawn_camera, "camera_step_granted": 3,
                       "minimum_scrolling_separation": 80, "previous_player_x_needed": pre_scroll_x,
                       "earliest_hypothetical_birth": earliest_spawn,
                       "enemy_left_speed_px_per_update": 0.5,
                       "extra_enemy_moves_granted": ["birth update", "overlap update"],
                       "earliest_possible_overlap": first_overlap,
                       "previous_mario_right": int(player_x(first_overlap - 1)) + SMALL_PLAYER_RIGHT,
                       "previous_enemy_left": enemy_x(first_overlap - 1) + PARATROOPA_LEFT,
                       "mario_right_at_overlap": int(player_x(first_overlap)) + SMALL_PLAYER_RIGHT,
                       "enemy_left_at_overlap": enemy_x(first_overlap) + PARATROOPA_LEFT,
                       "enemy_apex_granted_at_overlap": apex_y, "mario_y_at_stomp_granted": initial_y,
                       "mario_upward_speed_at_stomp": -4, "gravity_256ths_per_update": dry_gravity,
                       "bounce_updates_available": rise_updates, "pipe_deadline": DEADLINE,
                       "highest_possible_y": y_pixel, "highest_possible_y_with_fraction": y_ticks / 256,
                       "lowest_pipe_landing_y": 68},
    }, indent=2))


if __name__ == "__main__":
    main()
