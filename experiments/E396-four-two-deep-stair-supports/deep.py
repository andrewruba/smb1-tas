#!/usr/bin/env python3
"""Check the lowest dry stair and local floor launches in stock 4-2."""

import importlib.util
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
PRIOR = ROOT / "experiments/E392-four-two-lower-stair-renewal"
spec = importlib.util.spec_from_file_location("deep_renewal", PRIOR / "renewal.py")
renewal = importlib.util.module_from_spec(spec)
spec.loader.exec_module(renewal)
ingress, model, P = renewal.ingress, renewal.model, renewal.P
DEEP = (128, 144, 160, 176)
FIRST_STEP = {128: 672, 144: 656, 160: 640, 176: 608}
NEXT_STEP = {128: 688, 144: 672, 160: 656, 176: 640}


def incoming_control():
    lip = model.lip
    stairs = lip.stairs
    exp = ROOT / "experiments/E310-four-two-early-main-roof"
    movie = exp / "candidates/early-main-roof.fm2"
    trace, digest = stairs.pinned(lip.LOCAL / "E310/fceux-pilot-001", movie, 7509, 7522)
    earlier = renewal.load(exp / "evidence.json")
    assert (lip.roof.digest(movie), digest) == (earlier["pilot_movie_sha256"], earlier["pilot_trace_sha256"])
    poses = {frame: stairs.pose(ram) for frame, ram in trace.items()}
    for frame in range(7510, 7523):
        assert stairs.wall.step(poses[frame - 1], trace[frame][0x6FC]) == poses[frame]
    assert (poses[7510].x / P, poses[7510].y, poses[7510].state, poses[7510].motion[0]) == (667.0625, 128, 0, 40)
    assert (poses[7512].x / P, poses[7512].y, poses[7512].state) == (672.0625, 128, 0)
    assert trace[7513][0x6FC] & 128 and not trace[7514][0x6FC] & 128
    assert (poses[7513].x / P, poses[7513].y, poses[7513].state) == (674.5625, 123, 1)
    assert (poses[7522].x / P, poses[7522].y, poses[7522].state) == (697.0625, 96, 0)
    return dict(trace_sha256=digest, movie_sha256=lip.roof.digest(movie), hold=1,
                poses=[dict(frame=f, x=poses[f].x / P, y=poses[f].y, raw=poses[f].motion[0],
                            cached=poses[f].motion[2], fraction=poses[f].fraction,
                            grounded=poses[f].state == 0) for f in (7510, 7512, 7513, 7522)])


def terrain():
    solid = model.lip.stairs.wall.solid
    for y in DEEP[:-1]:
        x = FIRST_STEP[y]
        assert not solid(x - 1, y + 32) and solid(x, y + 32) and not solid(x, y + 16)
    assert not solid(608, 160) and solid(607, 160)
    floor = tuple(range(608, 960, 16))
    assert all(solid(x, y) for x in floor for y in (208, 224))
    assert all(solid(768, y) for y in range(64, 225, 16))
    checked = 0
    for top in (112, *DEEP[:-1]):
        foot = model.FOOT[top] // P
        for x in range(foot - 1, foot + 10):
            for y in range(top, top + 21):
                contact = model.stair.probes(x, y, True)
                if y < top + 5 and x >= foot:
                    assert contact[:2] == ("support", top)
                elif top + 5 <= y < top + 16:
                    assert (contact[0] == "deep") == (x >= foot)
                elif y >= top + 16:
                    assert contact == ("support", top + 16, 1)
                checked += 1
    return dict(floor_columns=len(floor), checked_contacts=checked, first_floor_x=608,
                west_pipe_end=608, tread_tiles=FIRST_STEP)


def transfers(upper, lower, prior):
    updates, minimum = 0, None
    profiles = 0
    for height in upper:
        for force, speed, rise, _, _, hold in model.families():
            for _, y, vertical in model.vertical(height, speed, force, rise, hold):
                updates += 1
                assert updates <= 35_000
                if vertical >= 0 and y >= 112:
                    assert 112 <= y <= 116
                    minimum = vertical if minimum is None else min(minimum, vertical)
                    break
            else:
                raise RuntimeError("A downward profile missed the Y112 comparison window")
            profiles += 1
    assert profiles == 495 and minimum >= 3

    # After each missed shallow band, the last ordinary foot check was
    # west of its tread. From there the descent gets at most four deep
    # samples. A cap entry first loses a pixel and then gains at most
    # one per remaining sample. The next right side cannot advance X.
    deep_samples = (63 - 53) // minimum + 1
    offset = -1 + 40 - P + (deep_samples - 1) * P
    assert offset + 2 < 10 * P
    fresh = {y: (model.FOOT[y - 16] + offset) / P for y in DEEP}
    assert all(round(x * P) <= lower[y] for y, x in fresh.items())

    falling_minimum = None
    for force, *_ in model.jump.CLASSES:
        for fraction in range(256):
            for _, y, speed in model.vertical(48, 0, force, 0, 0, fraction):
                updates += 1
                assert updates <= 35_000
                if y >= 64:
                    falling_minimum = speed if falling_minimum is None else min(falling_minimum, speed)
                    break
    assert falling_minimum >= 3
    ground_offset = -1 + 24 - P + ((63 - 53) // falling_minimum) * P

    # The stock force and fraction profiles were exhausted in E392.
    # Translate each offset over the verified local bends down to the floor.
    archived = prior["departures"]["caps"]
    jump_free = []
    for start in (*upper, *DEEP[:-1]):
        for landing in DEEP:
            if landing <= start:
                continue
            if landing - start <= 64:
                old = next(row for row in archived if row["source"] == 48 and row["target"] == 48 + landing - start)
                shift = model.FOOT[landing - 16] - model.FOOT[old["target"] - 16]
                x = round(old["best"] * P) + shift
            else:
                # The original drop is already faster than three pixels
                # at its first lower band and keeps this lower speed bound.
                x = model.FOOT[landing - 16] + ground_offset
            assert x <= lower[landing]
            jump_free.append(dict(source=start, target=landing, x=x / P))
    return dict(profiles=profiles, vertical_updates=updates, min_downward_at_Y112=minimum,
                max_deep_samples=deep_samples, first_deep_caps=fresh, translated_no_jump=jump_free,
                no_jump_minimum_after_16=falling_minimum)


def pipe_head(arrivals, targets):
    hits = [group for group in arrivals if group["head"]]
    if not hits:
        return None
    if [group["height"] for group in hits] != [176] or hits[0]["head"]["x"] >= 600:
        return dict(closed=False, reason="Head outside the floor's western pipe range")
    latest_head = round(hits[0]["head"]["x"] * P)
    # Allow every solid head position consistent with some ascent age
    # and the maximum westward travel from the local floor's west end.
    earliest = {}
    profile_updates = 0
    for force, speed, rise, _, _, hold in model.families():
        for age, y, vy in model.vertical(176, speed, force, rise, hold):
            profile_updates += 1
            if vy >= 0:
                break
            west = model.FOOT[176] - 40 * age
            earliest[y] = min(earliest.get(y, west), west)
    lowest_possible = {y: 0 for y in targets}
    largest_diagnostic = 0
    y_checks = 0
    head_rows = []
    for y, west in sorted(earliest.items()):
        bits = model.shape(y, False).get(("head", None, None), 0)
        bits &= model.from_x(west)
        bits &= model.DOMAIN ^ model.from_x(latest_head + 1)
        if not bits:
            continue
        x = model.eastmost(bits)
        head_rows.append((y, x / P))
        # After the head branch sets speed 1, even zero vertical fraction
        # can gain at least one raw speed per 256 stock gravity units.
        # Cap the granted lower bound at 4 to allow all fast-fall resets.
        # Grant a favorable pixel on the head update and raw 40 thereafter.
        floor = y
        for age in range(100):
            y_checks += 1
            if floor >= 207:
                break
            east = x + P + 40 * age
            largest_diagnostic = max(largest_diagnostic, east)
            for target in targets:
                if floor <= target + 4:
                    lowest_possible[target] = max(lowest_possible[target], east)
            floor += min(4, 1 + (96 * age) // 256)
    # A clipped far-west path starts even farther away than these bands.
    assert model.WEST - 1 + P + 100 * 40 < min(targets.values())
    assert head_rows
    closed = largest_diagnostic < model.INNER and all(x <= targets[y] for y, x in lowest_possible.items())
    return dict(closed=closed, earliest_rise_y=min(earliest), eastmost_at_any_depth=largest_diagnostic / P,
                strongest_support_caps=ingress.encode({y: x for y, x in lowest_possible.items() if x}),
                geometry_bands=head_rows, scalar_checks=y_checks, profile_updates=profile_updates)


def prefer(profile):
    apex, force, hold, *_ = profile
    return (force != 144 or hold != 1,
            not (apex % 16 in (5, 6, 7)), force, hold)


def run():
    _, upper, pins = renewal.setup()
    previous = renewal.load(PRIOR / "evidence.json")
    assert previous["status"] == "stationary"
    assert previous["pins"]["rom_sha256"] == pins["rom_sha256"]
    assert previous["pins"]["terrain_sha256"] == pins["terrain_sha256"]
    upper = {int(y): round(x * P) for y, x in previous["limits"].items()}
    measured = incoming_control()
    new = {}
    for height in DEEP:
        model.FOOT[height] = (FIRST_STEP[height] - (12 if height < 176 else 0)) * P
        model.SIDE[height] = (NEXT_STEP[height] - 13) * P
        new[height] = (NEXT_STEP[height] - 2) * P - 1
        # A west-domain excursion cannot return to a new gate within
        # even 100 updates at the stock net displacement cap.
        assert model.FOOT[height] + min(new.values()) - 2 * model.WEST > model.DEPTH * 40

    geometry = terrain()
    guards = {y: x - 2 for y, x in new.items()}
    targets = upper | guards
    opposite = transfers(upper, guards, previous)
    ingress.priority = prefer
    ingress.WIDTH = 150_000
    model.TRANSITIONS = 19_000_000
    work = ingress.new_work()
    arrivals = ingress.compare(new, targets, work, 32_000)
    expanded = ingress.extend(arrivals, targets)
    ground = renewal.closed(expanded, 2)
    head = pipe_head(arrivals, targets)
    assert geometry["checked_contacts"] + (head["scalar_checks"] if head and "scalar_checks" in head else 0) <= 30_000
    assert opposite["vertical_updates"] + (head.get("profile_updates", 0) if head else 0) <= 35_000

    further, continuation = ingress.new_work(), []
    if any(group["inner"] for group in arrivals):
        status = "direct inner probe admitted"
    elif any(group["cut"] for group in arrivals):
        status = "partial dry comparison"
    elif head and not head["closed"]:
        status = "closed dry apart from head contact" if expanded == targets else "head and support boundary"
    elif not all(row["closed"] for row in ground.values()):
        status = "open lower grounded guard"
    elif expanded == targets:
        status = "stationary"
    else:
        model.TRANSITIONS = 14_000_000
        rerun = {y: x for y, x in expanded.items() if x > targets[y]}
        continuation = ingress.compare(rerun, expanded, further, 25_000)
        final = ingress.extend(continuation, expanded)
        if any(group["inner"] for group in continuation):
            status = "continued inner probe admitted"
        elif any(group["cut"] or group["head"] for group in continuation) or final != expanded:
            status = "partial increased comparison"
        else:
            status = "stationary increased comparison"

    print(json.dumps(dict(pins=pins, observed=measured, terrain=geometry, starts=ingress.encode(new),
                          upper=ingress.encode(upper), guards=ingress.encode(guards), transfers=opposite,
                          arrivals=arrivals, work=work, pipe_head=head, ground=ground, expansions=ingress.encode(expanded),
                          continuation=continuation, continuation_work=further, status=status), indent=2))


if __name__ == "__main__":
    run()
