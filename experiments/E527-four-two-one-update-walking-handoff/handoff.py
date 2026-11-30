#!/usr/bin/env python3
"""Check a grounded walking setup for the earlier NES 4-2 brick handoff."""

from collections import Counter
from itertools import product
import json
from pathlib import Path
import sys


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = ROOT / "local/experiments/E527"
E218 = HERE.parent / "E218-four-two-first-strip-coast"
E183 = HERE.parent / "E183-four-two-early-upper-side"
E477 = HERE.parent / "E477-four-two-stacked-launch-prep"
FIRST, LAUNCH, FOOT, SIDE, LAST = 6896, 6901, 6923, 6931, 6938
MOVIE = E218 / "candidates/west-camera-coast.fm2"

sys.path.insert(0, str(HERE.parent / "E320-four-two-fast-release-source"))
import carry
sys.path.insert(0, str(HERE.parent / "E512-four-two-faster-head-bump-takeoff"))
from takeoff import window


def controls():
    tape, tape_hash = carry.pin_samples(MOVIE, OUT.parent / "E218/fceux-hold-001")
    old = E183 / "candidates/extended-walking-hold.fm2"
    old_rows, old_hash = carry.pin_samples(old, OUT.parent / "E183/fceux-deep-001")
    start, foot, side = tape[FIRST], old_rows[6924], old_rows[6932]
    assert (carry.x16(start), start[0xce], start[0x57], start[0x700], carry.camera(start)) == (
        11969, 112, 40, 40, 636
    )
    assert (carry.x16(foot), foot[0xce], foot[0x57], carry.camera(foot)) == (12671, 53, 0, 680)
    assert side[0x785] == 16 and side[0x490] == 253 and carry.camera(side) == 680
    return tape, dict(cap_trace_sha256=tape_hash, walking_trace_sha256=old_hash,
                      cap_movie_sha256=carry.digest(MOVIE), walking_movie_sha256=carry.digest(old),
                      opening=carry.pose(FIRST, start), later_foot=carry.pose(6924, foot),
                      later_side=carry.pose(6932, side))


def bound(tape):
    previous = LAUNCH - 1
    ground_steps = previous - FIRST
    root = carry.x16(tape[FIRST])
    raw_cap_ground, raw_cap_air = 40, 24
    optimistic = root + ground_steps * raw_cap_ground + (FOOT-previous) * raw_cap_air
    charged = optimistic - (raw_cap_ground-raw_cap_air)
    source = carry.load(E477 / "evidence.json")["geometry"]["left_probe_profiles"]
    profiles = [row for row in source if row["launch"] == LAUNCH and row["camera"] == 680
                and row["first_frame"] == FOOT and row["left_probe"] == SIDE and row["launch_cache_class"] < 25]
    assert {tuple(row["a_held"]) for row in profiles} == {(17,), (19,)}
    assert all(row["first_x16"] == optimistic and row["inward_feet"] == 7 for row in profiles)
    after_first_west_and_east_feet = charged + (-1+profiles[0]["inward_feet"])*16
    # After a signed correction raw speed is zero. At most +2 raw can
    # advance on the first side check, even if its mask allows Right.
    side_probe_x = after_first_west_and_east_feet + 2
    return dict(profile_records=profiles, optimistic_prefoot_x16=optimistic,
                actual_setup_grant_prefoot_x16=charged, camera_x_at_granted_foot=charged//16-112,
                shortfall_to_camera680_x16=792*16-charged, side_preprobe_x16=side_probe_x,
                shortfall_to_side_x16=798*16-side_probe_x)


def recipes():
    histories = {}
    follow = dict(right=carry.RIGHT, both=carry.BOTH, coast=carry.NEUTRAL)
    for stop, (style, pad), hold in product(range(FIRST+1, LAUNCH), follow.items(), (17, 19)):
        changes = [(stop, stop, carry.BOTH),
                   (FOOT+1, FOOT+1, carry.BRAKE), (FOOT+2, SIDE, carry.NEUTRAL)]
        if stop+1 < LAUNCH:
            changes.append((stop+1, LAUNCH-1, pad))
        name = f"prep{stop}-{style}-a{hold}"
        histories[name] = carry.route(FIRST, LAST, [(LAUNCH, hold)], changes)
    return histories


def observations(tape):
    carry.OUT = OUT
    histories = recipes()
    job = carry.job_for(MOVIE, FIRST, LAST, histories.items(), ((FIRST, LAST),))
    assert len(job["trials"]) <= 24 and job["limits"]["max_emulated_frames"] <= 8_100
    data, receipt = carry.batch("walking-edge", MOVIE, job, True)
    baseline = data.pop("baseline")
    assert all(baseline[f] == tape[f] for f in baseline.keys() & tape.keys())
    walking, resets, sides = [], [], []
    classes = Counter()
    for name, rows in data.items():
        at_launch = rows[LAUNCH]
        cache = rows[LAUNCH-1][0x700]
        low_class = at_launch[0x70a]
        classes[low_class] += 1
        if low_class not in (96, 112):
            continue
        walking.append((carry.x16(rows[FOOT]), name, rows))
        reset = next(((f, row) for f, row in rows.items()
                      if f >= LAUNCH and row[0x57] == 0 and row[0x785] == 16), None)
        if reset:
            resets.append((reset[0], carry.x16(reset[1]), name, reset[1]))
        sides.extend((name, f) for f, row in rows.items()
                     if f in range(FOOT+1, SIDE+1) and row[0xce] in range(64, 72)
                     and row[0x490] == 253 and carry.camera(row) <= 680)
        assert cache < 25
    strongest = max(walking, key=lambda item: (item[0], item[1]))
    best_stop = max(resets, key=lambda item: (item[1], -item[0], item[2]), default=None)
    assert not sides, "Actual earlier inward side qualifies for an original-start replay"
    pin = None
    if best_stop:
        _, _, name, _ = best_stop
        movie = OUT / "walking-edge/candidates" / f"{name}.fm2"
        assert carry.digest(movie) == receipt["candidates"][movie.name]
        window.OUT, window.FIRST, window.LAST = OUT, FIRST, LAST
        independent, sha = window.pin(movie, "earliest-walking-foot")
        assert independent == data[name]
        pin = dict(movie_sha256=carry.digest(movie), trace_sha256=sha, matches=len(independent),
                   points=[carry.pose(f, independent[f]) for f in (6900, FOOT, SIDE)])
    return dict(receipt={key: value for key, value in receipt.items() if key != "candidates"},
                vertical_force_counts=dict(sorted(classes.items())), walking_histories=len(walking),
                early_inward_side_histories=len({name for name, _ in sides}),
                best_walking_on_6923=carry.pose(FOOT, strongest[2][FOOT]) | {"trial": strongest[1]},
                maximum_walking_launch_x16=max(carry.x16(rows[LAUNCH-1]) for _, _, rows in walking),
                best_first_reset=carry.pose(best_stop[0], best_stop[3]) | {"trial": best_stop[2]} if best_stop else None,
                diagnostic_pin=pin)


def run():
    tape, proof = controls()
    return dict(controls=proof, corrected_bound=bound(tape), native=observations(tape))


if __name__ == "__main__":
    print(json.dumps(run(), indent=2))
