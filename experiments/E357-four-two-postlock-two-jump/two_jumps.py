#!/usr/bin/env python3
"""Check the timing of two dry jumps from the measured 4-2 roof lock."""

import json
from pathlib import Path
import sys


ROOT = Path(__file__).resolve().parents[2]
E350 = ROOT / "experiments/E350-four-two-direct-roof-jumps"
sys.path[:0] = [str(E350), str(ROOT / "experiments/E355-four-two-direct-jump-movement-phases")]
import jump
import phases


def reverse_speed_bounds(options, count):
    reachable = set(range(-jump.CAP, 0))
    maxima = []
    for _ in range(count):
        reachable = {raw for raw, following in options.items() if following & reachable}
        maxima.append(max(reachable))
    return maxima


def main():
    root, _, cohorts, controls = phases.verified_controls()
    measured = {key: value for key, value in controls["measured"].items() if key != "selected_movie_hashes"}
    assert len(root) == measured["measured_states"] == 64

    minimum_ages = {}
    for kind in jump.CLASSES:
        gravity, velocity, rise, _, _ = kind
        full_hold = (abs(velocity) * 256 + rise - 1) // rise
        minimum_ages[gravity] = min(jump.arc(kind, held)[0] for held in range(1, full_hold + 1))
    shortest = min(minimum_ages.values())
    first_reland = jump.LOCK + shortest
    first_second_jump = first_reland + 1
    last_second_jump = jump.LAST_GATE - shortest + 1
    last_first_reland = last_second_jump - 1

    movement = {raw: set(jump.envelope.ground_choices(raw)) for raw in range(-jump.CAP, jump.CAP + 1)}
    assert all(set(jump.sky_options(raw)) <= following for raw, following in movement.items())
    pre_reverse_caps = reverse_speed_bounds(movement, 7)
    start_x = 882 * 16 + 1
    available_before_reverse = last_first_reland - jump.LOCK - 1
    earlier_updates = available_before_reverse - len(pre_reverse_caps)
    eastmost_before_reverse = start_x + earlier_updates * jump.CAP + sum(pre_reverse_caps)
    eastmost_at_last_reland = start_x + (last_first_reland - jump.LOCK) * jump.CAP
    assert eastmost_at_last_reland < jump.WALL
    assert eastmost_before_reverse < jump.EDGE

    # Before a normal reland the first jump therefore stays inside the
    # ground graph's X cap. Both ground and air speeds are eligible there.
    last_relaxed_launch = max(launch for launch, _, _ in cohorts)
    assert last_relaxed_launch < first_second_jump
    print(json.dumps({
        "controls": {key: value for key, value in controls.items() if key != "measured"},
        "measured_lock": measured,
        "minimum_ordinary_reland_ages": minimum_ages,
        "earliest_first_reland": first_reland,
        "earliest_second_launch": first_second_jump,
        "latest_second_launch_from_absolute_pace": last_second_jump,
        "latest_first_reland": last_first_reland,
        "pre_reversal_speed_maxima": pre_reverse_caps,
        "cap_speed_updates_granted_before_reversal_window": earlier_updates,
        "eastmost_x_before_reversal": eastmost_before_reverse / 16,
        "eastmost_x_at_last_reland_from_cap": eastmost_at_last_reland / 16,
        "roof_edge_x": jump.EDGE / 16,
        "east_wall_x": jump.WALL / 16,
        "relaxed_qualifying_cohorts": sum(map(len, cohorts.values())),
        "latest_relaxed_qualifying_launch": last_relaxed_launch,
    }, indent=2))


if __name__ == "__main__":
    main()
