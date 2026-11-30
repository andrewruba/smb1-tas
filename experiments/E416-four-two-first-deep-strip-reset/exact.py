#!/usr/bin/env python3
"""Recover the later qualifying dry foot families with exact controller motion."""

from collections import Counter, defaultdict
from dataclasses import replace
from functools import cache, lru_cache
import json
from time import monotonic

import first_deep as deep


G = deep.GEOMETRY
HOLD, STRIP = G.hold_model, G.strip
MOVE = HOLD.contact
PHYSICS = MOVE.physics
LOCAL = deep.restart.LOCAL
ROOT = deep.restart.ROOT
AIR = STRIP.AIR
GROUND = HOLD.GROUND
START, END = deep.FIRST, deep.BRIDGE
MAX_MOVES, MAX_WIDTH, MAX_SECONDS = 18_000_000, 160_000, 80
FIRST_ATTEMPT = {"opening": 897_572, "carry": 691_982}
FIRST_CAMERAS = (744, 745, 746)


def read_ram(trace):
    return {int(row["frame"]): bytes.fromhex(row["ram_hex"]) for row in G.rows(trace)}


def vertical_samples(launch):
    arc = {launch + age: sample for age, sample in enumerate(deep.restart.approach.arcade(25, 11))}
    assert arc[launch + 16][:2] == (118, 0)
    assert arc[launch + 24][:2] == (134, 4)
    assert max(arc) == launch + 35
    return arc


def pinned(label, movie):
    folder = LOCAL / label
    trace = folder / "trace.csv"
    receipt = deep.restart.read_json(folder / "validation.json")
    tools = deep.restart.read_json(ROOT / "toolchain.json")
    assert receipt["status"] == "complete" and receipt["trace_sha256"] == G.digest(trace)
    assert receipt["hashes"]["movie"] == G.digest(movie)
    assert receipt["hashes"]["rom"] == tools["baseline"]["rom_file_sha256"]
    assert receipt["hashes"]["emulator"] == tools["fceux"]["binary_sha256"]
    return read_ram(trace)


def relative_motion(pose, pad, jumps):
    moving = replace(pose, state=1) if jumps else pose
    if jumps and pad & 4 and pad & 3:
        pad &= ~15
    return MOVE.relative_motion(moving, pad)


@lru_cache(maxsize=100_000)
def transitions(pose, jumps, grounded):
    choices = GROUND if grounded else AIR
    result = {}
    for mask in choices:
        moved = relative_motion(pose, mask, jumps)
        result.setdefault(moved, mask)
    return tuple(result.items())


def before_collision(pose, camera, moved):
    x_before = pose.x16 // 16
    x_step = moved.x16 // 16 - x_before
    if x_step > 0 and x_before - camera >= 80:
        camera += x_step - (x_step > 1 and x_before - camera < 112)
    return camera


def exact_step(model, camera, moved, y, falling, grounded):
    if grounded:
        return moved, camera, deep.AIR
    hit = model.probe(moved.x16 // 16, y, falling)
    if hit in (deep.HEAD, deep.LAND):
        return None, camera, hit
    if hit == deep.DEEP:
        revised, timer = STRIP.stop(moved, 0, moved.moving == 2)
    elif hit in (deep.EAST, deep.WEST):
        revised, timer = STRIP.stop(moved, 0, hit == deep.EAST)
    else:
        return moved, camera, deep.AIR
    return revised, camera, hit if timer else deep.AIR


def exact_control(tiles):
    trace = pinned("E130/fceux-earlier-thin-strip-001", G.CONTROLS[0][1])
    arc = vertical_samples(6924)
    probe = deep.Screen(tiles)
    for frame in range(START + 1, 6941):
        pose, camera, _ = STRIP.state(trace[frame - 1])
        expected, expected_camera, timer = STRIP.state(trace[frame])
        mask = trace[frame][0x6FC]
        is_launch = frame == 6924
        at = relative_motion(replace(pose, x16=0), mask, is_launch)
        moved = replace(at, x16=pose.x16 + at.x16, collision=255)
        next_camera = before_collision(pose, camera, moved)
        y, vy, *_ = arc.get(frame, (176, 0))
        assert (trace[frame][0xCE], G.ram_vertical(trace[frame])[1]) == (y, vy)
        got, camera, hit = exact_step(probe, next_camera, moved, y, vy >= 0, frame < 6924)
        assert (got, camera, 16 if hit == deep.DEEP else 0) == (expected, expected_camera, timer), frame
    assert STRIP.trace_check(trace) == 23
    return dict(precontact_updates=19, held_updates=23)


def catalog():
    archives = {key: G.contacts(source, milestone) for key, (source, milestone) in enumerate(G.ARCHIVES)}
    archives[len(archives)] = G.contacts("E340/scout-001", "brick-stop")
    all_contacts = [contact for rows in archives.values() for contact in rows]
    controls, _ = G.pinned_controls()
    chosen, _, _ = G.choose(all_contacts, controls)
    e340 = {G.root_key(contact) for contact in chosen}
    e224, _ = STRIP.archived()
    by_group = defaultdict(set)
    filenames = {}
    late_trace = pinned("E151/fceux-rising-pass-001",
                        G.EXPERIMENTS / "E151-four-two-second-strip-underpass/candidates/rising-pass.fm2")
    late = late_trace[6941]
    all_contacts.append(G.Contact(6941, late,
                                  G.EXPERIMENTS / "E151-four-two-second-strip-underpass/candidates/rising-pass.fm2",
                                  "", "E151/fceux-rising-pass-001"))
    all_contacts.extend(controls)
    arc = vertical_samples(6924)
    root_vertical = arc[6940]
    result = {}
    for contact in all_contacts:
        if not 6940 <= contact.frame <= 6942:
            continue
        key = G.root_key(contact)
        move, camera, timer = contact.motion
        if (key[-1] != root_vertical or camera not in FIRST_CAMERAS or timer != 16
                or move.moving != 1 or move.collision != 254 or (move.x16 + 16) // 16 - camera != 112):
            continue
        group = contact.frame, camera
        by_group[group].add(contact.motion)
        filenames.setdefault(group, str(contact.movie.relative_to(ROOT)))
    for group, observed in sorted(by_group.items()):
        frame, camera = group
        result[f"{frame}/{camera}"] = dict(
            observed_states=len(observed), sample_movie=filenames[group],
            states_in_E224=sum(frame == 6940 and motion in e224 for motion in observed),
            states_in_E340=sum((frame, motion, root_vertical) in e340 for motion in observed))
    return result, by_group, root_vertical


class Comparison:
    def __init__(self, tiles):
        self.model = deep.Screen(tiles)
        self.moves = Counter()
        self.started = monotonic()
        self.peak = 0

    def layer(self, active):
        if len(active) > MAX_WIDTH:
            raise deep.LimitReached("exact layer cap")
        self.peak = max(self.peak, len(active))

    def count(self, phase, number):
        if self.moves.total() + sum(FIRST_ATTEMPT.values()) + number > MAX_MOVES:
            raise deep.LimitReached("exact movement cap")
        self.moves[phase] += number
        if monotonic() - self.started >= MAX_SECONDS:
            raise deep.LimitReached("exact time cap")

    def backward_bound(self):
        arc = vertical_samples(6924)
        first, last = 6940, 6948

        @cache
        def limit(age, x, raw, direction, timer):
            if first + age == last or timer == 1:
                return x + deep.restart.restart(raw, timer - 1)
            y, vy, *_ = arc[first + age + 1]
            best = 0
            choices = range(max(-40, raw - 2), min(40, raw + 2) + 1)
            self.count("backward_bound", len(choices))
            for speed in choices:
                at = x + speed
                hit = self.model.probe(at // 16, y, vy >= 0)
                if hit in (deep.HEAD, deep.LAND):
                    continue
                after = deep.relaxed_response(at, speed, direction, timer, hit)
                best = max(best, limit(age + 1, *after[:4]))
            return best

        return limit

    def opening(self, launch, initial):
        stop = launch + 16
        arc = vertical_samples(launch)
        active, contacts = {initial: b""}, {}
        x_min = (FIRST_CAMERAS[0] + 112) * 16
        for frame in range(START + 1, stop + 1):
            following = {}
            for (pose, camera), path in active.items():
                jumps = frame == launch
                if (jumps and pose.cache < 25) or pose.x16 + deep.restart.restart(pose.speed, stop - frame + 1) < x_min:
                    continue
                options = transitions(replace(pose, x16=0), jumps, frame <= launch)
                self.count("opening", len(options))
                for at, mask in options:
                    moved = replace(at, x16=pose.x16 + at.x16, collision=255)
                    if moved.x16 + deep.restart.restart(moved.speed, stop - frame) < x_min:
                        continue
                    next_camera = before_collision(pose, camera, moved)
                    if next_camera > FIRST_CAMERAS[-1]:
                        continue
                    y, vy, *_ = arc.get(frame, (176, 0))
                    after, _, hit = exact_step(self.model, next_camera, moved, y, vy >= 0, frame < launch)
                    if after is None:
                        continue
                    pad = mask | (128 if launch <= frame < launch + 11 else 0)
                    if frame == stop:
                        if hit == deep.DEEP and moved.speed >= 0 and moved.moving == 1 and next_camera in FIRST_CAMERAS:
                            contacts.setdefault((after, next_camera, 16), path + bytes((pad,)))
                    elif hit == deep.AIR:
                        key = after, next_camera
                        if key not in following:
                            if len(following) == MAX_WIDTH:
                                raise deep.LimitReached("exact opening layer cap")
                            following[key] = path + bytes((pad,))
            active = following
            self.layer(active)
        return contacts

    def carry(self, launch, contacts, bound):
        stop = launch + 16
        arc = vertical_samples(launch)
        last_contact = launch + 24
        floor = max(arc)
        active = {(motion, False): inputs for motion, inputs in contacts.items()}
        best, qualifiers, terminal = {}, {}, Counter()
        for frame in range(stop + 1, last_contact + deep.TIMER):
            following = {}
            for (prior, hopped), inputs in active.items():
                pose, camera, timer = prior
                held_floor = (camera + 131) * 16
                if frame > last_contact:
                    if pose.x16 + deep.restart.restart(pose.speed, timer - 1) < held_floor:
                        continue
                elif bound(frame - 1 - stop, pose.x16, pose.speed, 1 if pose.moving == 1 else -1, timer) < held_floor:
                    continue
                on_floor = pose.state == 0
                for fresh in (False, True) if on_floor and not hopped else (False,):
                    options = transitions(replace(pose, x16=0), fresh, on_floor)
                    self.count("carry", len(options))
                    for at, mask in options:
                        moved = replace(at, x16=pose.x16 + at.x16, collision=255)
                        next_timer = timer - 1
                        if frame <= last_contact:
                            y, vy, *_ = arc[frame]
                            moved, _, hit = exact_step(self.model, camera, moved, y, vy >= 0, False)
                            if moved is None:
                                continue
                            if hit != deep.AIR:
                                next_timer = deep.TIMER
                        elif frame == floor:
                            assert self.model.probe(moved.x16 // 16, arc[frame][0], True) == deep.LAND
                            moved = replace(moved, state=0)
                        path = inputs + bytes((mask | (128 if fresh else 0),))
                        if next_timer == 1:
                            terminal[camera] += 1
                            offset, pace = deep.restart.project(moved.x16, camera, moved.speed, 1, frame)
                            ranking = offset, pace
                            old = best.get(camera)
                            if old is None or ranking > old[0]:
                                best[camera] = (ranking, frame, moved, path)
                            if (offset >= deep.restart.CAMERA_GATE and pace >= deep.restart.PACE_GATE
                                    and (camera not in qualifiers or ranking > qualifiers[camera][0])):
                                qualifiers[camera] = ranking, frame, moved, path
                        else:
                            # Beyond the brick band, equal motion on the flat
                            # floor has equal future displacement and contact
                            # dates. Keeping the farthest X preserves both gates.
                            identity = replace(moved, x16=0) if frame >= last_contact else moved
                            key = (identity, camera, next_timer), hopped or fresh
                            previous = following.get(key)
                            if previous is None and len(following) == MAX_WIDTH:
                                raise deep.LimitReached("exact carry layer cap")
                            if previous is None or moved.x16 > previous[0].x16:
                                following[key] = moved, path
            self.layer(following)
            active = {((moved, key[0][1], key[0][2]), key[1]): masks
                      for key, (moved, masks) in following.items()}
        assert not active

        def summarize(lead):
            (offset, pace), frame, pose, pads = lead
            return dict(frame=frame, x=pose.x16 / 16, raw=pose.speed, held_offset=offset / 16,
                        bridge_x_upper=pace / 16, masks=list(pads))

        return dict(terminal_counts=dict(terminal), leaders={c: summarize(row) for c, row in best.items()},
                    qualifiers={c: summarize(row) for c, row in qualifiers.items()})


def report():
    _, tiles = deep.verified_controls()
    controls = exact_control(tiles)
    sources, observed, vertical = catalog()
    folder = LOCAL / "E130/fceux-fast-descent-001"
    pose, camera, timer = STRIP.state(read_ram(folder / "trace.csv")[START])
    assert timer == 0 and pose.state == 0 and pose.cache == pose.speed == 40
    model = Comparison(tiles)
    bound = model.backward_bound()
    rows = []
    try:
        for launch in (6926, 6925):
            row = dict(launch=launch, frame=launch + 16, cameras=FIRST_CAMERAS)
            rows.append(row)
            contacts = model.opening(launch, (pose, camera))
            row["contact_counts"] = dict(Counter(contact[1] for contact in contacts))
            row["matches_archive"] = dict(Counter(c for key in contacts for c in (key[1],)
                                                 if key in observed[launch + 16, c]))
            row["carry"] = {}
            for c in (745, 746, 744):
                try:
                    candidates = {key: path for key, path in contacts.items() if key[1] == c}
                    row["carry"][c] = model.carry(launch, candidates, bound)
                except deep.LimitReached as cause:
                    row["carry"][c] = dict(interruption=str(cause))
                    if "layer" not in str(cause):
                        raise
    except deep.LimitReached as cause:
        row["interruption"] = str(cause)
    return dict(controls=controls, matching_vertical=vertical, archive=sources, branches=rows,
                movement_checks=dict(model.moves), first_attempt_checks=FIRST_ATTEMPT,
                peak_width=model.peak)


if __name__ == "__main__":
    print(json.dumps(report(), sort_keys=True, indent=2))
