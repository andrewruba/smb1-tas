#!/usr/bin/env python3
"""Compare a stock NES 4-2 dry run-off, shallow reentry and a new takeoff."""

import importlib.util
import json
from pathlib import Path


HERE = Path(__file__).resolve().parent
EXP = HERE.parent
ROOT = HERE.parents[1]
LOCAL = ROOT / "local/experiments"
LOCK, FIRST, LAST, GATE = 7596, 7626, 7635, 7710
CAP, EDGE, WALL = 40, 957*16, 979*16
FALL_FORCES = (96, 112, 144)
REFERENCES = (EXP / "E342-four-two-roof-release-envelope/evidence.json",
              EXP / "E348-four-two-slow-gravity-roof/evidence.json",
              EXP / "E357-four-two-postlock-two-jump/evidence.json")


def import_experiment(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


earlier = import_experiment("shallow_reentry_brake", EXP / "E534-four-two-earlier-e278-lip-brake/brake.py")
slow = import_experiment("shallow_reentry_fall", EXP / "E348-four-two-slow-gravity-roof/slow.py")
carry, roof, stairs = earlier.carry, earlier.roof, earlier.stairs


def check_controls():
    tile_digest = stairs.setup_terrain()
    original, first_digest = carry.pin_samples(earlier.SOURCE, LOCAL / "E122/fceux-retimed-roof-001")
    e579 = EXP / "E579-four-two-earlier-west-offset-turn"
    fast_movie = e579 / "candidates/earlier-offset-support.fm2"
    winning, second_digest = carry.pin_samples(fast_movie, LOCAL / "E579/fceux-earlier-offset-support-minimal")
    assert carry.fm2.read_movie(earlier.SOURCE)[3][:7236] == carry.fm2.read_movie(fast_movie)[3][:7236]
    assert original[7161][0x0e] == 3 and original[7161][0x6ff] == 0
    assert all(original[f][0x750:0x752] == bytes((47, 0)) for f in range(7161, 7237))
    assert not carry.live(original[7235]) and carry.live(original[7236])
    assert (carry.x16(original[7236]), original[7236][0xce], original[7236][0x1d]) == (384, 176, 0)

    opening = EXP / "E146-four-two-warp-opening-jumps/evidence.json"
    checkpoint = carry.load(opening)["model"]
    assert (checkpoint["terminal_frame"], checkpoint["terminal_x"]) == (7268, 62.0625)
    cap_x = int(checkpoint["terminal_x"]*16) + CAP*(LOCK-checkpoint["terminal_frame"])
    assert (cap_x, carry.x16(original[LOCK]), original[LOCK][0xce], original[LOCK][0x57]) == (
        14113, 14113, 32, 40)
    assert (carry.camera(original[LOCK]), original[LOCK][0x6d6]) == (770, 6)
    tiles = roof.terrain(original[LOCK])
    for label, rows, release, end, expected in (
        ("E122", original, 7631, 7659, (15004, 232)),
        ("E579", winning, 7632, 7660, (14969, 232)),
    ):
        assert not rows[release-1][0x1d] and rows[release][0x1d] == 2
        assert (carry.x16(rows[end]), rows[end][0x57]) == expected
        assert (rows[end][0xce], rows[end][0x1d]) == (128, 0)
        for f in range(release, end+1):
            state = rows[f]
            assert carry.live(state) and carry.camera(state) == 770 and state[0x6d6] == 6
            assert roof.terrain(state) == tiles and all(slot == 0 for slot in state[0xf:0x15])
            assert stairs.wall.step(stairs.pose(rows[f-1]), state[0x6fc]) == stairs.pose(state), (label, f)

    assert all(tiles[col, 4] for col in (58, 59)) and not tiles[60, 4]
    assert all(not tiles[col, 3] for col in range(58,62)) and tiles[62, 3]
    deepest = winning[7660]
    target = carry.x16(deepest)-sum(min(40, 24+2*age) for age in range(1, GATE-7660+1))
    assert target == 13025
    samples = [f for f in range(7633,7640) if 32 <= winning[f][0xce] <= 36]
    assert samples == list(range(7633,7637))
    outgoing_x = carry.x16(winning[7632])
    outgoing_raw = winning[7632][0x57]
    shortest = outgoing_x + sum(outgoing_raw-2*age for age in range(1,5))
    assert (outgoing_x,outgoing_raw,shortest) == (15318,9,15334)
    assert all(carry.x16(winning[f]) > EDGE for f in samples)
    return cap_x, tiles, target, dict(
        terrain_sha256=tile_digest, e122_trace_sha256=first_digest, e579_trace_sha256=second_digest,
        opening_checkpoint_sha256=carry.digest(opening), stock_ordered_updates=58,
        e122_support=carry.pose(7659, original[7659]), e579_support=carry.pose(7660, deepest),
        e579_favorable_x=target/16,
        e579_shallow_window=dict(launch_x=outgoing_x/16, launch_speed=outgoing_raw, samples=samples,
                                 stock_last_x=carry.x16(winning[samples[-1]])/16, last_x_floor=shortest/16))


def first_departures(cap_x):
    eastmost = dict.fromkeys(range(-CAP,CAP+1), cap_x)
    choices = {raw: tuple(set(slow.envelope.ground_choices(raw))) for raw in eastmost}
    buckets, moves = {}, 0
    for f in range(LOCK+1, LAST+1):
        farthest, departures = {}, set()
        for prior, x in eastmost.items():
            for speed in choices[prior]:
                moves += 1
                farthest[speed] = max(farthest.get(speed, -1), x+speed)
                if speed > 0 and f >= FIRST:
                    departures.update((plus+speed, speed)
                                      for plus in range(EDGE-speed,min(EDGE-1,x)+1))
        # Keep x outside the lip as an additional grant to paths that
        # were airborne before their first ordinary dry release.
        eastmost = farthest
        if f >= FIRST:
            buckets[f] = departures
    assert min(buckets) == FIRST and buckets[FIRST]
    assert cap_x+CAP*(FIRST-LOCK-1) < EDGE <= cap_x+CAP*(FIRST-LOCK)
    qualified = slow.envelope.ground_limits(LOCK, cap_x)
    assert all(qualified[f] <= buckets[f] for f in buckets)
    return buckets, moves


def shallow_ages(gravity):
    profiles = {}
    for fraction in range(256):
        ages = tuple(age for age, y in enumerate(slow.dry_fall(gravity, fraction), 1) if 32 <= y <= 36)
        assert ages == tuple(range(1, len(ages)+1))
        profiles.setdefault(ages, []).append(fraction)
    return profiles


def compare_reentry(buckets, tiles):
    results, moves = {}, 0
    global_min = None
    for gravity in FALL_FORCES:
        grouped = shallow_ages(gravity)
        limit = max(map(len, grouped))
        # A wall stop can be granted on the first airborne update. It
        # still leaves too much empty shaft to regain the shallow foot.
        wall_floor = WALL-16-sum(min(24,2*t) for t in range(1,limit+1))
        assert wall_floor >= EDGE
        winners = {}
        for f, pairs in buckets.items():
            for (x, initial) in sorted(pairs):
                before, speed = x, initial
                for age in range(1, limit+1):
                    moves += 1
                    speed = max(-24, speed-2)
                    before += speed
                    if before < EDGE:
                        assert any(tiles[(before//16+dx)//16,4] for dx in (3,12))
                        for ages, fractions in grouped.items():
                            if age in ages:
                                key = f+age, f, x, initial, before, speed, fractions[0]
                                if f not in winners or key < winners[f]:
                                    winners[f] = key
                        break
        dates = sorted(winners)
        data = dict(groups={len(ages): len(fractions) for ages, fractions in grouped.items()},
                    max_shallow_age=limit, wall_retreat_x_floor=wall_floor/16,
                    earliest_reland=None, release_summaries={})
        if dates:
            least = min(winners.values())
            global_min = least[0] if global_min is None else min(global_min, least[0])
            data["earliest_reland"] = least[0]
        for f in buckets:
            result = winners.get(f)
            data["release_summaries"][f] = None if result is None else dict(
                reland_frame=result[0], departure_x=result[2]/16, departure_raw=result[3],
                reland_x=result[4]/16, reland_raw=result[5], first_fraction=result[6])
        results[gravity] = data
    return global_min, results, moves


def dry_follow_up(target, reland_date, tile_sha):
    fast, slow_evidence, jumps = (carry.load(path) for path in REFERENCES)
    fast = fast["relaxed"]
    assert fast["checks"]["terrain_sha256"] == slow_evidence["controls"]["terrain_sha256"] == tile_sha
    assert fast["checks"]["wall_projection"] == slow_evidence["controls"]["wall_projection"] == 814.25
    wall_bound = int(fast["checks"]["wall_projection"]*16)
    comparison_date = 7634
    fast_on_date = fast["cohorts"][str(comparison_date)]["profiles"]
    assert all(profile["roots"] == 820 for profile in fast_on_date.values())
    fast_bound = min(v["best"]["projected_x16"] for v in fast_on_date.values())
    # Authenticate the complete older slow-force receipt. The two
    # local reports carry its otherwise omitted per-date minima.
    slow_inputs = [LOCAL / "E348" / name for name in ("screen.json","remaining.json")]
    archives = [carry.load(p) for p in slow_inputs]
    assert all(r["controls"] == slow_evidence["controls"] and r["departure_pairs"] == 820 for r in archives)
    profiles = [p for a in archives for p in a["reports"]]
    assert len(profiles) == slow_evidence["complete_profiles"] == 11
    assert sum(p["advances"] for p in profiles) == slow_evidence["advances"]
    late_bounds = {144: fast_bound}
    slow_nonwall = {}
    for gravity, report in slow_evidence["classes"].items():
        assert report["departure_dates"][str(comparison_date)]["granted_pairs"] == 820
        receipts = [p for p in profiles if p["gravity"] == int(gravity)]
        tracked = [p["fractions"] for p in report["profiles"]]
        assert all(a["fractions"] == b for a,b in zip(receipts, tracked, strict=True))
        at_date = [p["ground_position_bounds"][str(comparison_date)] for p in receipts]
        nonwall = min(entry[option]["projected_x16"] for entry in at_date for option in ("best_support","best_bypass")
                      if entry[option] is not None)
        late_bounds[int(gravity)] = min(wall_bound, nonwall)
        slow_nonwall[int(gravity)] = nonwall/16
    assert all(b > target for b in late_bounds.values())
    earliest_next = reland_date+1 if reland_date is not None else LAST+2
    # If the first reland needs a departure later than our window, its
    # next dry fall or fresh jump also starts after this date.
    latest_fresh_gate = GATE-((EDGE-target+CAP-1)//CAP)
    min_fresh_age = min(jumps["minimum_ordinary_reland_ages"].values())
    earliest_new_gate = earliest_next + min_fresh_age - 1
    assert latest_fresh_gate == 7652 and min_fresh_age == 21
    return dict(earliest_new_departure=earliest_next, earlier_wall_bound=wall_bound/16,
                dry_comparison_date=comparison_date, all_dry_bounds={g: x/16 for g,x in late_bounds.items()},
                dry_slow_nonwall=slow_nonwall, dry_closed=earliest_next >= comparison_date,
                earliest_fresh_downward_gate=earliest_new_gate, latest_viable_fresh_downward_gate=latest_fresh_gate,
                fresh_closed=earliest_new_gate > latest_fresh_gate,
                records={p.parent.name: carry.digest(p) for p in REFERENCES},
                slow_receipts={p.name: carry.digest(p) for p in slow_inputs})


def run():
    cap_x, tiles, target, verified = check_controls()
    departures, ground_moves = first_departures(cap_x)
    reland, results, air_moves = compare_reentry(departures, tiles)
    assert ground_moves + air_moves <= 1_500_000
    continuation = dry_follow_up(target, reland, verified["terrain_sha256"])
    return dict(controls=verified, ground_moves=ground_moves, air_moves=air_moves,
                admitted_pairs={f: len(roots) for f, roots in departures.items()},
                reentry=results, earliest_relaxed_reland=reland, continuation=continuation)


if __name__ == "__main__":
    print(json.dumps(run(), indent=2))
