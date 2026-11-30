#!/usr/bin/env python3
"""Compare independent unassisted steering into the first 4-2 upper gap."""

import argparse
from collections import Counter
from functools import cache
import json
from pathlib import Path
import sys


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "experiments/E363-four-two-early-gap-full-carry"))
import gap


model, shelf, carry = gap.model, gap.shelf, gap.carry
MOVIE = ROOT / "experiments/E128-four-two-clip-steering/candidates/upper-shelf-run.fm2"
TRACE = ROOT / "local/experiments/E128/fceux-upper-shelf-001"
MOVIE_SHA = "fa025e7518acd7217528d5b89d848c92e4a011c96124c54e623fd37b6cd3913d"
FIRST, LAST = 6775, 6796
EARLY, EARLIEST = 6789, 6787
UPPER_ADVANCES, UPPER_WIDTH = 8_000_000, 350_000
LOCAL = ROOT / "local/experiments/E366"
GROUND = tuple({shelf.horizontal.input_class(pad, True, True): pad for pad in
                shelf.horizontal.RAW_MASKS}.values())


def controls():
    archive, trace_hash = carry.pin_samples(MOVIE, TRACE)
    assert carry.digest(MOVIE) == MOVIE_SHA
    expected = [(6775, 445.5625, 0), (6782, 463.0625, 2), (6784, 468.0625, 0)]
    for frame, x, grounded in expected:
        ram = archive[frame]
        assert (carry.x16(ram) / 16, ram[0xCE], ram[0x1D], ram[0x57]) == (x, 112, grounded, 40)
    assert all(carry.live(archive[f]) and not any(archive[f][0x0F:0x15]) for f in range(FIRST, LAST + 1))
    start = shelf.observed(archive[FIRST])
    assert (start.x, start.y, start.motion, start.camera, start.timer) == (
        7129, 112, (40, 64, 40, 1, 1, True, 10), 333, 0,
    )
    tiles = {cell: tile for cell, tile in gap.terrain(archive[FIRST]).items() if tile in gap.SOLID}
    assert tuple(tiles[x, 144] for x in (448, 464, 480)) == (0x5A, 0, 0x52)
    prior = gap.starting_states()
    base = gap.measure(FIRST, MOVIE, trace_hash, {f: archive[f] for f in range(FIRST, LAST + 1)})
    assert base[0][2] == tiles and base[1]["control_moves"] == LAST - FIRST
    pin = gap.PREVIOUS / "candidates/upper-gap-contact.fm2"
    saved, pin_hash = carry.pin_samples(pin, gap.ARCHIVE / "pinned-gap")
    stop = next(f for f in range(6788, max(saved) + 1) if saved[f][0x1D] == 0 and saved[f][0xCE] == 128)
    assert stop == 6790
    reproduction = gap.measure(FIRST, pin, pin_hash, {f: saved[f] for f in range(FIRST, stop + 1)})
    assert reproduction[0][2] == tiles and reproduction[1]["control_moves"] == stop - FIRST
    known = {(frame, state) for (frame, state, _), _ in prior.values()}
    archived = carry.load(gap.ARCHIVE / "gap-report.json")
    for summary in archived["batches"]:
        directory = gap.ARCHIVE / summary["batch"]
        assert carry.digest(directory / "trace.csv") == summary["trace_sha256"]
        for name, frame, ram in carry.observed(directory):
            if name != "baseline" and FIRST < frame <= LAST and carry.live(ram) and ram[0x785] == 16:
                state = shelf.observed(ram)
                if classify(state, tiles):
                    known.add((frame, state))
    return start, tiles, known, dict(upper=base[1], changed=reproduction[1],
                                    old={name: proof for name, (_, proof) in prior.items()},
                                    archived_contacts=len(known))


def classify(after, tiles):
    if after.timer != 16 or after.motion[0] != 0:
        return None
    if after.sides not in (1, 2):
        return None
    east = after.sides == 1
    before_x = after.x // 16 + (-1 if east else 1)
    y, vy = after.y, after.vy
    if 117 <= y <= 127 and vy >= 0 and any(
            (before_x + offset) // 16 == 30 and tiles.get((480, (y + 32) & ~15)) == 0x52 for offset in (3, 12)):
        return "deep-east" if east else "deep-west"
    if (before_x + (2 if east else 13)) // 16 == 30 and tiles.get((480, (y + 24) & ~15)) == 0x52:
        if after.state == 0 and y == 128:
            return "held-floor"
        return "side-east" if east else "side-west"
    return None


def optimistic_reach(x, speed, frames):
    return x + model.maximum_motion(max(0, speed), frames)


@cache
def fall_samples(y, vy, force, fraction, fall, updates):
    heights = []
    for _ in range(updates):
        whole, fraction = divmod(fraction + force, 256)
        y += vy + whole
        whole, force = divmod(force + fall, 256)
        vy += whole
        if vy >= 4 and force >= 128:
            vy, force = 4, 0
        heights.append(y)
    return tuple(heights)


def early_height_and_position(state, frame, end):
    departure = end - 5
    if state.state == 0 and state.y == 112:
        return state.x < 468 * 16 and state.x + 40 * (departure - frame) >= 461 * 16
    if state.timer:
        return True
    if frame <= departure and state.x < 468 * 16:
        # Grant an immediate renewed departure after a western contact.
        return True
    heights = fall_samples(state.y, state.vy, state.force, state.fraction, state.fall, end - frame)
    return any(117 <= y < 160 and state.x + 56 * age >= 467 * 16 and state.x - 56 * age < 496 * 16
               for age, y in enumerate(heights, 1))


@cache
def maximum_unimpeded(raw, updates):
    return sum(min(40, max(0, raw) + (255 + 456 * i) // 256) for i in range(1, updates + 1))


def first_reset_reachable(state, frame, end):
    if state.state == 0 and state.y == 112:
        return early_height_and_position(state, frame, end)
    if frame <= end - 5 and state.x < 468 * 16:
        return True
    heights = fall_samples(state.y, state.vy, state.force, state.fraction, state.fall, end - frame)
    for age, y in enumerate(heights, 1):
        if not 117 <= y < 160:
            continue
        # A non-X480 east correction must use a tile at X448 or
        # farther west. The left probe reaches it through X461.9375.
        no_prior_hit = state.x + maximum_unimpeded(state.motion[0], age)
        other_hit = 463 * 16 - 1 + maximum_unimpeded(0, age - 1)
        needed = (468 if y < 120 else 467) * 16
        if max(no_prior_hit, other_hit) >= needed:
            return True
    return False


def compare(start, tiles, known, end=LAST, strict=False, limit=UPPER_ADVANCES):
    states = {start: b""}
    results, layers = {}, []
    rejected, advances, stop = Counter(), 0, None
    for frame in range(FIRST + 1, end + 1):
        upcoming = {}
        for before, path in states.items():
            for pad in GROUND if before.state == 0 else model.AIR:
                if advances >= limit:
                    stop = frame, "advances"
                    break
                advances += 1
                try:
                    after = model.move(tiles, before, pad)
                except model.TerrainChange:
                    rejected["mutable contact"] += 1
                    continue
                except KeyError:
                    rejected["unsupported tile"] += 1
                    continue
                if after.y >= 160 or (after.x >= 482 * 16 and after.y <= 112 and not after.timer):
                    rejected["outside first approach"] += 1
                    continue
                if optimistic_reach(after.x, after.motion[0], shelf.CHECK - frame) < shelf.TARGET:
                    rejected["pace"] += 1
                    continue
                kind = classify(after, tiles)
                if kind:
                    results.setdefault((frame, after), (kind, path + bytes((pad,))))
                    if strict:
                        continue
                if after.x + model.maximum_motion(after.motion[0], end - frame) < 467 * 16:
                    rejected["outside first-contact reach"] += 1
                    continue
                if strict and not first_reset_reachable(after, frame, end):
                    rejected["first-reset geometry"] += 1
                    continue
                if end < LAST and not strict and not early_height_and_position(after, frame, end):
                    rejected["early height or departure"] += 1
                    continue
                upcoming.setdefault(after, path + bytes((pad,)))
                if len(upcoming) > UPPER_WIDTH:
                    stop = frame, "states"
                    break
            if stop:
                break
        layers.append(dict(frame=frame, states=len(upcoming), advances=advances, contacts=len(results)))
        if stop:
            break
        states = upcoming
    grouped = {}
    for key, (kind, path) in results.items():
        frame, state = key
        projected = optimistic_reach(state.x, state.motion[0], shelf.CHECK - frame)
        item = model.position_summary(frame, state) | dict(kind=kind, projected_x=projected / 16,
                                                           novel=key not in known, pads=list(path))
        row = grouped.setdefault(kind, dict(states=0, novel=0, furthest=None, earliest=None, widest=None))
        row["states"] += 1
        row["novel"] += key not in known
        for label, score in (("furthest", lambda a: (-a["x"], a["frame"], a["camera"])),
                             ("earliest", lambda a: (a["frame"], a["camera"], -a["x"])),
                             ("widest", lambda a: (a["camera"], a["frame"], -a["x"]))):
            if row[label] is None or score(item) < score(row[label]):
                row[label] = item
    return results, known, dict(complete=not stop, stopped=stop, advances=advances, layers=layers,
                                contacts=grouped, rejected=dict(rejected))


def candidates(contacts, known, count=4):
    ranked = []
    for key, (kind, path) in contacts.items():
        frame, state = key
        if key not in known and model.camera_possible(state, shelf.CHECK - frame):
            ranked.append((frame, state, kind, path))
    def overall(row):
        frame, state, _, _ = row
        return (-optimistic_reach(state.x, state.motion[0], shelf.CHECK - frame), state.camera, -state.x)
    def camera(row):
        frame, state, _, _ = row
        return state.camera, frame, -state.x
    selectors = [(ranked, overall), (ranked, camera),
                 ([r for r in ranked if r[2] == "deep-east"], overall),
                 ([r for r in ranked if r[2] == "held-floor"], overall), (ranked, overall)]
    picks, tried = [], set()
    for pool, key in selectors:
        chosen = min((r for r in pool if (r[0], r[1]) not in tried), key=key, default=None)
        if chosen:
            picks.append(chosen)
            tried.add(chosen[:2])
        if len(picks) == count:
            break
    return picks, len(ranked)


def compact_report():
    stems = ("check", "early", "first-reset", "earliest", "next-update")
    saved = {name: carry.load(LOCAL / f"{name}.json") for name in stems}
    stages = {name: data["approach"] for name, data in saved.items()}
    assert sum(stages[name]["advances"] for name in stems[1:]) <= UPPER_ADVANCES
    carries = [result for data in saved.values() for result in data["selected"]]
    assert len(carries) <= 4
    return dict(controls=saved["earliest"]["controls"], approaches=stages, carries=carries)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("contacts", "carry", "early", "first-reset", "earliest", "next-update", "report"))
    stage = parser.parse_args().stage
    if stage == "report":
        print(json.dumps(compact_report(), indent=2, sort_keys=True))
        return
    start, tiles, previous, proof = controls()
    strict = stage in ("first-reset", "earliest", "next-update")
    checks = UPPER_ADVANCES
    count = 4
    if strict:
        filenames = ["early.json"]
        if stage in ("earliest", "next-update"):
            filenames.append("first-reset.json")
        if stage == "next-update":
            filenames.append("earliest.json")
        for filename in filenames:
            earlier = carry.load(LOCAL / filename)
            checks -= earlier["approach"]["advances"]
            count -= len(earlier["selected"])
            for row in earlier["selected"]:
                origin = row["origin"]
                state = origin["full_state"]
                motion = tuple(state["motion"])
                previous.add((origin["frame"], shelf.Pose(**(state | dict(motion=motion)))))
    end = {"early": EARLY, "first-reset": EARLY, "earliest": EARLIEST, "next-update": EARLIEST + 1}.get(stage, LAST)
    contacts, known, report = compare(start, tiles, previous, end=end, strict=strict, limit=checks)
    selected, eligible = candidates(contacts, known, count) if count else ([], 0)
    evidence = []
    for index, (frame, state, kind, path) in enumerate(selected, 1):
        origin = dict(kind=kind, **model.position_summary(frame, state), pads=list(path), full_state=state._asdict())
        if stage != "contacts":
            job = gap.compare(f"novel-{index}", (frame, state, tiles))
            result = gap.compact({}, {"carry": job})["results"]["carry"]
            evidence.append(dict(origin=origin, result=result))
        else:
            evidence.append(origin)
    print(json.dumps(dict(controls=proof, approach=report, eligible=eligible, selected=evidence), indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
