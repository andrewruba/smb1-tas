#!/usr/bin/env python3
"""Check first Y64 and Y48 stair supports from lower stock 4-2 jumps."""

from collections import defaultdict
import importlib.util
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
EXPERIMENTS = ROOT / "experiments"
RELANDS = EXPERIMENTS / "E387-four-two-alternating-stair-relands"
LOWER = EXPERIMENTS / "E377-four-two-lower-stair-direct-jump"


def module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    return result


alternate = module("ingress_relands", RELANDS / "alternate.py")
direct = module("ingress_previous", LOWER / "direct.py")
P, INNER, WIDTH = alternate.P, alternate.INNER, alternate.WIDTH
LOWER_HEIGHTS = (80, 96, 112)


def profiles(height):
    for force, speed, rise, low, high, hold in alternate.families():
        trajectory = tuple(alternate.vertical(height, speed, force, rise, hold))
        apex = min(y for _, y, _ in trajectory)
        yield (apex, force, hold, low, high, trajectory)


def priority(profile):
    apex, force, hold, *_ = profile
    preferred = 53 <= apex <= 55 or 37 <= apex <= 39
    return not preferred, force, hold


def feasible(height, launch_limit, limits, work, update_cap):
    outcome = dict(height=height, launch_limit=launch_limit / P, completed=0, preferred=[],
                   head=None, inner=None, improved={}, cut=None)
    for apex, force, hold, low, high, trajectory in sorted(profiles(height), key=priority):
        profile = dict(force=force, hold=hold, apex=apex)
        if 53 <= apex <= 55 or 37 <= apex <= 39:
            outcome["preferred"].append(profile)
        lanes = alternate.reverse_lanes(trajectory, limits, work)
        if lanes is None:
            outcome["cut"] = profile | {"cause": "reverse limit"}
            break
        active = alternate.origins(height, launch_limit, low, high)
        for age, y, vy in trajectory:
            if work["updates"] == update_cap:
                outcome["cut"] = profile | {"age": age, "cause": "profile limit"}
                return outcome
            work["updates"] += 1
            incoming = defaultdict(int)
            for (old, direction), bits in active.items():
                options = alternate.jump.sky_options(old)
                if work["forward"] + work["backward"] + len(options) > alternate.TRANSITIONS:
                    outcome["cut"] = profile | {"age": age, "cause": "forward limit"}
                    return outcome
                work["forward"] += len(options)
                for raw in options:
                    moving = 1 if raw > 0 else 2 if raw < 0 else direction
                    incoming[raw, moving] |= alternate.shift(bits, raw) & lanes[age]
            following = defaultdict(int)
            for (raw, moving), bits in incoming.items():
                for (surface, level, side), mask in alternate.shape(y, vy >= 0).items():
                    before = bits & mask
                    if not before:
                        continue
                    x = alternate.eastmost(before)
                    row = profile | dict(age=age, y=y, raw=raw, direction=moving, x=x / P)
                    if surface == "head":
                        if outcome["head"] is None or x / P > outcome["head"]["x"]:
                            outcome["head"] = row
                        continue
                    if surface != "deep" and level >= 48 and side == 2 and x >= INNER:
                        outcome["inner"] = row
                        return outcome
                    contact = moving if surface == "deep" else side
                    blocked = (contact == 1 and raw >= 0) or (contact == 2 and raw <= 0)
                    after = alternate.shift(before, -P if contact == 1 else P) if blocked else before
                    if not after:
                        continue
                    if surface == "support":
                        post = alternate.eastmost(after)
                        if level in limits and post > limits[level]:
                            prior = outcome["improved"].get(level)
                            if prior is None or post / P > prior["post"]:
                                outcome["improved"][level] = row | dict(post=post / P, side=side, reset=blocked)
                    elif y < 207:
                        following[0 if blocked else raw, moving] |= after
            active = following
            width = sum(bits.bit_count() for bits in active.values())
            work["width"] = max(work["width"], width)
            if width > WIDTH:
                outcome["cut"] = profile | {"age": age, "cause": "layer width"}
                return outcome
            if not active:
                break
        if active:
            outcome["cut"] = profile | {"age": age, "cause": "vertical horizon"}
            break
        outcome["completed"] += 1
    return outcome


def compare(source, targets, work, update_cap):
    groups = []
    for height, limit in source.items():
        group = feasible(height, limit, targets, work, update_cap)
        groups.append(group)
        if group["inner"] or group["cut"]:
            break
    return groups


def extend(groups, limits):
    result = dict(limits)
    for group in groups:
        for height, row in group["improved"].items():
            result[height] = max(result[height], round(row["post"] * P))
    return result


def new_work():
    return dict(forward=0, backward=0, updates=0, width=0)


def encode(bounds):
    return {height: x / P for height, x in bounds.items()}


def ground_stop(grants, gain):
    evidence = {}
    for height, limit in grants.items():
        right = alternate.SIDE[height]
        inner = right + 11 * P
        last_blocked = limit + gain
        catch = right - 1 + 40 - P
        band = alternate.from_x(right) & (alternate.DOMAIN ^ alternate.from_x(last_blocked + 1))
        shape = alternate.shape(height, True)
        right_only = band & ~shape.get(("support", height, 1), 0) == 0
        closed = right_only and catch <= limit and last_blocked < inner
        evidence[height] = dict(clear_side_step_stop=catch / P, blocked_side_next_x=last_blocked / P,
                                inner_x=inner / P, verified_right_side=right_only, closed=closed)
    return evidence


def native_y80():
    path = ROOT / "local/experiments/E072/stair-side-001"
    episode = "j7528-h1-both7542-h6"
    receipt = json.loads((path / "run.json").read_text())
    trace = path / "trace.csv"
    movie = path / "candidates" / f"{episode}.fm2"
    digest = alternate.lip.roof.digest
    assert receipt["status"] == "complete" and receipt["outputs_sha256"][trace.name] == digest(trace)
    assert receipt["candidate_sha256"][movie.name] == digest(movie)
    frame = 7554
    stairs = alternate.lip.stairs
    ram = stairs.trace(trace, frame, frame, episode)[frame]
    pose = stairs.pose(ram)
    assert (pose.x / P, pose.y, pose.state, pose.motion[0], pose.motion[2], ram[0x490]) == (723.4375, 80, 0, 0, 24, 254)
    return dict(episode=episode, frame=frame, x=pose.x / P, y=pose.y, raw=pose.motion[0],
                abs_cache=pose.motion[2], collision_bits=ram[0x490], movie_sha256=digest(movie),
                trace_sha256=digest(trace))


def run():
    _, control = direct.controls()
    prior = json.loads((LOWER / "evidence.json").read_text())
    normalized = json.loads(json.dumps(control))
    assert all(prior["controls"][key] == value for key, value in normalized.items())
    assert direct.carry.digest(direct.lower.SOURCE) == prior["controls"]["source_sha256"]
    friction = direct.lower.table(direct.lower.SOURCE.read_text(), "FrictionData")
    ground_gain = (2 * max(friction) + 255) // 256
    assert ground_gain == 2
    upper = json.loads((RELANDS / "evidence.json").read_text())
    assert upper["outcome"] == "stationary"
    source_terrain = alternate.lip.stairs.setup_terrain()
    assert source_terrain == upper["controls"]["terrain_sha256"]
    alternate.stair = direct.stair
    source = {}
    for height, next_step in direct.STAIR_HEIGHTS:
        alternate.FOOT[height] = (next_step - 28) * P
        alternate.SIDE[height] = (next_step - 13) * P
        source[height] = (next_step - 2) * P - 1
        assert source[height] / P == prior["results"][str(height)]["east_zero_speed_x"]
        assert alternate.FOOT[height] - 40 * alternate.DEPTH > alternate.WEST
    targets = {int(y): round(value * P) for y, value in upper["bounds"].items()}
    alternate.TRANSITIONS = 12_000_000
    ingress_work = new_work()
    ingress = compare(source, targets, ingress_work, 30_000)
    raised = extend(ingress, targets)
    passes, ground_checks, continuation_work = [], [], new_work()
    if any(group["inner"] for group in ingress):
        status = "direct inner probe admitted"
    elif any(group["cut"] for group in ingress):
        status = "incomplete ingress"
    elif raised == targets:
        status = "no new support apart from head boundary" if any(group["head"] for group in ingress) else "no new support"
    else:
        status = "incomplete continuation"
        alternate.TRANSITIONS = 8_000_000
        for _ in range(2):
            # A settled player in this band is already stopped on positive
            # raw. Their next positive move can grow only from zero.
            stopped = ground_stop(raised, ground_gain)
            ground_checks.append(stopped)
            if not all(row["closed"] for row in stopped.values()):
                status = "ground side premise needs a separate check"
                break
            groups = compare(raised, raised, continuation_work, 17_000)
            passes.append(dict(grants=encode(raised), groups=groups))
            if any(group["inner"] for group in groups):
                status = "continued inner probe admitted"
                break
            if any(group["cut"] for group in groups):
                break
            next_grant = extend(groups, raised)
            if next_grant == raised:
                head = any(group["head"] for group in groups + ingress)
                status = "stationary apart from head boundary" if head else "stationary continuation"
                break
            raised = next_grant
    print(json.dumps(dict(verified_E377=control, native_Y80=native_y80(), terrain_sha256=source_terrain, support_targets=encode(targets),
                          ingress=ingress, ingress_work=ingress_work, ground_checks=ground_checks, continuation=passes,
                          continuation_work=continuation_work, status=status), indent=2))


if __name__ == "__main__":
    run()
