#!/usr/bin/env python3
"""Compare gameplay inputs before the first stacked brick in stock NES 4-2."""

from collections import Counter
from bisect import bisect_right
from dataclasses import replace
from functools import lru_cache
from pathlib import Path
import json
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
LOCAL = ROOT / "local/experiments"
OUT = LOCAL / "E477"
sys.path.insert(0, str(HERE.parent / "E464-four-two-west-camera-side-probe"))
import probe

contact, carry, handoff, hold = probe.contact, probe.carry, probe.handoff, probe.hold
steering, side = contact.steering, contact.side
FIRST, BRIDGE = 6896, 6982
START_X, CAP = 11969, 40
CAMERA, MINIMUM, MAXIMUM = 681, 12700, 12703
CONTROL = HERE.parent / "E458-four-two-stacked-strip-contact-phase/candidates/refined-stacked-strip.fm2"
FAST = HERE.parent / "E461-four-two-stacked-strip-release-phase/candidates/release-force.fm2"
LIMIT, WIDTH = 10_000_000, 200_000
AIR = (64, 65, 66, 67)


def arc(launch, held, cache, end):
    vertical = (112, *handoff.gravity.leap(cache)[1:])
    for frame in range(launch, end + 1):
        vertical = handoff.gravity.fall(vertical, frame < launch + held)
        yield frame, vertical


def geometry(tiles):
    tests = 0
    summary = Counter()
    side_profiles = []

    @lru_cache(maxsize=24_000)
    def advance(positions, y, descending, cap):
        nonlocal tests
        open_positions, stops, last_x = [], [], -1
        for old_x in positions:
            end_x = min(old_x + cap, 795 * 16 - 1)
            for x in range(max(old_x, last_x + 1), end_x + 1):
                hit = handoff.probe(tiles, x, y, descending)
                tests += 1
                if hit in ("air", "left"):
                    open_positions.append(x)
                elif hit in ("deep", "right") and x >= 792 * 16:
                    stops.append((x, hit))
            last_x = end_x
        return tuple(open_positions), tuple(stops)

    for launch in range(6897, 6904):
        final_shelf_x = min(765 * 16 - 1, START_X + CAP * (launch - FIRST - 1))
        for cache in (0, 16, 25):
            profiles = {}
            for held in range(1, 33):
                profile = tuple(arc(launch, held, cache, 6943))
                profiles.setdefault(profile, []).append(held)
            for path, lengths in profiles.items():
                summary["profiles"] += 1
                positions = tuple(range(START_X, final_shelf_x + 1))
                best = {}
                for index, (frame, (y, speed, *_)) in enumerate(path):
                    if not positions or y > 71 and speed >= 0:
                        break
                    # An unimpeded walking-class takeoff starts with raw
                    # speed below 25. Directional air friction limits
                    # positive movement to 24 and a coast retains old raw.
                    positions, stops = advance(positions, y, speed >= 0, CAP if cache >= 25 else 24)
                    for before, hit in stops:
                        if speed < 0:
                            summary["rising_right_contacts_outside_scope"] += 1
                            continue
                        camera = before // 16 - 112
                        summary[f"{hit}_at_camera_{camera}"] += 1
                        # Favor the east correction even on the first inward
                        # foot without charging the one-tick direction change.
                        x = before - 16
                        foot_responses = 0
                        for side_frame, (height, vy, *_) in path[index + 1:]:
                            tests += 1
                            check = handoff.probe(tiles, x, height, vy >= 0)
                            if check == "deep":
                                x += 16
                                foot_responses += 1
                                continue
                            if check == "left" and height <= 71:
                                option = (x, -side_frame, foot_responses, before, frame, y)
                                best[camera, hit] = max(option, best.get((camera, hit), option))
                            break
                for (camera, hit), (x, date, feet, before, first, first_y) in sorted(best.items()):
                    side_profiles.append(dict(launch=launch, a_held=lengths, launch_cache_class=cache,
                                              camera=camera, first_type=hit, first_frame=first, first_y=first_y,
                                              first_x16=before, inward_feet=feet, left_probe=-date, left_x16=x))
    assert tests <= 4_000_000
    return dict(position_tests=tests, counts=dict(summary), left_probe_profiles=side_profiles)


def flat_step(before, pad, tiles):
    pose, camera, timer = before
    assert timer == 0 and pose.state == 0
    moved = hold.contact.motion(pose, pad)
    if moved.x16 >= 765 * 16 or not any(tiles[((moved.x16 // 16 + p) & ~15), 144] for p in (3, 12)):
        return None
    assert moved.speed > 0
    return moved, camera + moved.x16 // 16 - pose.x16 // 16, 0


def moving_step(before, pad, f, launch, vertical, tiles):
    if f < launch:
        return flat_step(before, pad, tiles)
    if f == launch:
        pose, camera, timer = before
        if pose.cache < 25:
            return None
        before = replace(pose, state=1), camera, timer
    return contact.move(before, pad, vertical[f], tiles)


def air_contact_step(before, pad, frame, launch, path):
    shift = launch - 6899
    if frame <= 6921 + shift:
        return steering.foot_step(before, pad, path[frame][0])
    if frame > 6923 + shift and frame <= 6934 + shift:
        # Every viable opening is still directly over the lower strip.
        # Assert lower support in side.step on the first shallow floor sample.
        assert path[frame][0] < 117
    return side.step(before, pad, frame - shift)


def reference_check(roots, tiles, latest, trace):
    before = side.state(trace[FIRST])
    assert before in roots
    vertical = dict(arc(6899, 11, 25, 6934))
    early_matches = 0
    for f in range(FIRST + 1, 6916):
        saved = trace[f] if f <= 6908 else latest[f]
        assert all(saved[a] == 0 for a in (0x723, 0x704, 0x3A1))
        before = moving_step(before, saved[0x6FC], f, 6899, vertical, tiles)
        assert before == side.state(saved), (f, before, side.state(saved))
        early_matches += 1
    active = before
    for f in range(6916, 6939):
        saved = latest[f]
        active = air_contact_step(active, saved[0x6FC], f, 6899, vertical)
        assert active == side.state(saved), (f, active, side.state(saved))
    assert (active[0].x16, active[1], active[2]) == (13004, CAMERA, 1)
    return early_matches + 23


def allocate(budget, count):
    budget["checks"] += count
    if budget["checks"] > LIMIT:
        raise RuntimeError("Exact controller comparison reached its movement budget")


def contact_envelope(launch, first_contact, path, tiles):
    # Even with free choice of a one- to 40-tick forward step, every
    # retained exact X still needs a clear path to the first deep foot.
    # A final zero step cannot reach the target even if every ground
    # update is capped and each earlier airborne update runs two faster
    # than its successor.
    age = first_contact - launch
    assert START_X + CAP * (launch - FIRST - 1) + sum(min(CAP, 2 * f) for f in range(age + 1)) < MINIMUM
    allowed = {first_contact: tuple(range(MINIMUM, MAXIMUM + 1))}
    for f in range(first_contact - 1, FIRST, -1):
        next_x = allowed[f + 1]
        maximum = min(START_X + CAP * (f - FIRST), MAXIMUM - 1)
        eligible = []
        for x in range(START_X, maximum + 1):
            following_index = bisect_right(next_x, x)
            if following_index == len(next_x) or next_x[following_index] > x + CAP:
                continue
            if f < launch:
                clear = x < 765 * 16
            else:
                y, vy, *_ = path[f]
                clear = handoff.probe(tiles, x, y, vy >= 0) == "air"
            if clear:
                eligible.append(x)
        allowed[f] = tuple(eligible)
    return {f: frozenset(positions) for f, positions in allowed.items()}


@lru_cache(maxsize=None)
def minimum_air_travel(speed, updates):
    return sum(max(1, speed - 2 * age) for age in range(1, updates + 1))


def contact_identity(state):
    pose, camera, timer = state
    return replace(pose, running=int(bool(pose.running)), timer=0), camera, timer


def opening(roots, launch, tiles, budget):
    first_contact = launch + 16
    path = dict(arc(launch, 11, 25, 6934 + launch - 6899))
    envelope = contact_envelope(launch, first_contact, path, tiles)
    active = [(state, movie, b"") for state, movie in roots.items()]
    widths = {}
    before_budget = budget["checks"]
    for f in range(FIRST + 1, first_contact + 1):
        a = 128 if launch <= f < launch + 11 else 0
        buttons = hold.GROUND if f < launch else AIR
        later = {}
        allocate(budget, len(active) * len(buttons))
        for before, movie, pads in active:
            for raw in buttons:
                pad = raw | a
                after = moving_step(before, pad, f, launch, path, tiles)
                if after is None:
                    continue
                pose, camera, timer = after
                if f == first_contact:
                    keep = timer == 16 and camera == CAMERA and MINIMUM <= pose.x16 + 16 <= MAXIMUM
                else:
                    keep = (not timer and 0 < pose.speed <= CAP and camera <= CAMERA
                            and pose.x16 in envelope[f]
                            and pose.x16 + hold.optimistic(pose.speed, first_contact - f) >= MINIMUM
                            and (f < launch or pose.x16 + minimum_air_travel(pose.speed, first_contact - f) <= MAXIMUM))
                if keep:
                    # While airborne the game does not use RunningTimer,
                    # and RunningSpeed is read only as zero/nonzero.
                    key = contact_identity(after) if f >= launch else after
                    if key not in later:
                        later[key] = after, movie, pads + bytes((pad,))
        active = tuple(later.values())
        widths[f] = len(active)
        if len(active) > WIDTH:
            raise RuntimeError(f"Exact launch {launch} frame {f}: {len(active)} states exceed {WIDTH}")
    terminal = {state: (movie, pads) for state, movie, pads in active}
    assert all(pose.timer == 0 for pose, _, _ in terminal)
    return terminal, path, dict(checks=budget["checks"] - before_budget, widths=widths,
                                contact_facings=dict(sorted(Counter(p.facing for p, _, _ in terminal).items())),
                                contact_x16=dict(sorted(Counter(p.x16 for p, _, _ in terminal).items())))


def previous_contacts(tiles):
    checked_tiles, _, later, _ = contact.sources()
    assert checked_tiles == tiles
    novel, _, summary = contact.opening(contact.LATER, later, tiles)
    prior = {side.state(samples[6915]) for _, samples in later}
    assert len(prior) == summary["previous_contacts"]
    return {contact_identity(key) for key in set(novel) | prior}, summary


def follow(roots, path, launch, budget):
    shift = launch - 6899
    last = 6938 + shift
    active = {(state, False): details for state, details in roots.items()}
    end = {}
    widths = {}
    before_budget = budget["checks"]
    for f in range(6916 + shift, last + 1):
        following = {}
        for (before, jumped), (movie, pads) in active.items():
            options = AIR if before[0].state else hold.GROUND + tuple(mask | 128 for mask in AIR)
            allocate(budget, len(options))
            for raw in options:
                after = air_contact_step(before, raw, f, launch, path)
                if after is None:
                    continue
                pose, camera, timer = after
                if f >= 6923 + shift and (timer < 1 or
                        pose.x16 + hold.optimistic(pose.speed, timer - 1) < 16 * (camera + 131)):
                    continue
                hopped = jumped or bool(raw & 128)
                recipe = movie, pads + bytes((raw,))
                if timer == 1:
                    end.setdefault((f, after, hopped), recipe)
                else:
                    following.setdefault((after, hopped), recipe)
        active = following
        widths[f] = len(active)
        assert len(active) <= WIDTH
    assert not active
    return end, dict(checks=budget["checks"] - before_budget, widths=widths, held_states=len(end))


def held_recipe(key, ends):
    f, (pose, camera, timer), hopped = key
    movie, inputs = ends[key]
    return dict(frame=f, x16=pose.x16, camera=camera, raw=pose.speed, force=pose.force,
                facing=pose.facing, moving=pose.moving, running=pose.running, running_timer=pose.timer,
                side_timer=timer, hopped=hopped,
                optimistic_bridge_x16=pose.x16 + hold.optimistic(pose.speed, BRIDGE - f),
                source=movie.relative_to(ROOT).as_posix(), inputs=list(inputs))


def summarize(ends):
    def projection(key):
        f, (pose, camera, _), hopped = key
        return pose.x16 - camera * 16, pose.x16 + hold.optimistic(pose.speed, BRIDGE - f), not hopped

    leader = max(ends, key=projection, default=None)
    return dict(lead=held_recipe(leader, ends) if leader is not None else None,
                gap_132=sum(projection(key)[0] >= 132 * 16 for key in ends),
                joint_optimistic=sum(projection(key)[0] >= 132 * 16 and projection(key)[1] >= 14586 for key in ends))


def release_step(before, raw):
    pose, camera, timer = before
    assert pose.state == 0 and pose.x16 // 16 - camera >= 131 and timer in (0, 1)
    after = hold.contact.motion(pose, raw)
    assert any(800 <= after.x16 // 16 + point < 832 for point in (3, 12))
    return after, camera + after.x16 // 16 - pose.x16 // 16, 0


def restart(ends, fast):
    control = side.state(fast[6938])
    for frame in range(6939, 6944):
        assert fast[frame][0x6FC] == 65
        control = release_step(control, 65)
        assert control == side.state(fast[frame])
    outcomes, variants = {}, Counter()
    for key in ends:
        frame, held, hopped = key
        pose, _, _ = held
        if hopped or (pose.x16, pose.speed, pose.state) != (13004, 24, 0):
            continue
        after = held
        for _ in range(5):
            after = release_step(after, 65)
        variants[pose.facing, pose.force] += 1
        outcomes[key] = after
    leader = max(outcomes, key=lambda key: (outcomes[key][0].x16, outcomes[key][0].speed), default=None)
    return dict(tied_held_states=len(outcomes),
                tied_facing_and_force=[dict(facing=facing, force=force, count=count)
                                       for (facing, force), count in sorted(variants.items())],
                control_end_x16=control[0].x16, control_end_raw=control[0].speed,
                leading_end_x16=outcomes[leader][0].x16 if leader else None,
                leading_recipe=held_recipe(leader, ends) if leader else None)


def report():
    roots, _, _, tiles, prior = probe.read_roots()
    pinned_fast, fast_hash = carry.pin_samples(FAST, LOCAL / "E461/carry-trial-0023")
    assert (carry.x16(pinned_fast[6938]), carry.camera(pinned_fast[6938]), pinned_fast[6938][0x785]) == (13004, CAMERA, 1)
    stock, stock_hash = carry.pin_samples(CONTROL, LOCAL / "E458/pin-leader-1")
    leader_proof = carry.load(CONTROL.parent.parent / "evidence.json")["playback"]["leaders"][0]
    launch_parent = ROOT / leader_proof["model"]["parent"]
    launch_folder = launch_parent.parent.parent
    base = {f: ram for label, f, ram in carry.observed(launch_folder) if label == launch_parent.stem
            and FIRST <= f <= 6908}
    base_hash = carry.digest(launch_folder / "trace.csv")
    assert base_hash == prior["coast_trace_sha256"]
    assert base[6908] == stock[6908]
    assert (stock_hash, carry.digest(CONTROL)) == (leader_proof["trace_sha256"], leader_proof["movie_sha256"])
    assert all(handoff.terrain(stock[f]) == tiles for f in range(6908, 6939))
    matched = reference_check(roots, tiles, stock, base)
    open_geometry = geometry(tiles)
    tested, coverage = previous_contacts(tiles)
    budget, results = dict(checks=0), {}
    for launch in (6899, 6900):
        opened, path, opening_report = opening(roots, launch, tiles, budget)
        opened_keys = {contact_identity(key) for key in opened}
        reused = opened_keys & tested
        missed_prior = tested - opened_keys if launch == 6899 else set()
        novel = {key: value for key, value in opened.items() if launch != 6899 or contact_identity(key) not in tested}
        if launch == 6899:
            # The original measured control and all of E458's modeled
            # near-threshold openings fit within the expanded preparation.
            assert not {key for key in missed_prior if key[0].x16 + 16 >= MINIMUM}
        old = {key: value for key, value in opened.items() if launch == 6899 and contact_identity(key) in tested}
        old_ends, old_following = follow(old, path, launch, budget)
        unique_ends, unique_following = follow(novel, path, launch, budget)
        results[launch] = dict(opening=opening_report, old_equivalent=len(reused), novel_contacts=len(novel),
                               old_following=old_following, novel_following=unique_following,
                               all=summarize(old_ends | unique_ends), novel=summarize(unique_ends),
                               restart=restart(unique_ends, pinned_fast),
                               new_exact_ends=len(unique_ends.keys() - old_ends.keys()))
        (OUT / f"opening-{launch}.json").write_text(json.dumps(results[launch], indent=2) + "\n")
    return dict(start_phases=len(roots), matched_reference_updates=matched,
                pins=dict(prior, earliest=base_hash, e458=stock_hash, e461=fast_hash), geometry=open_geometry,
                previous_e458=coverage, exact_checks=budget["checks"], results=results)


if __name__ == "__main__":
    print(json.dumps(report(), indent=2))
