#!/usr/bin/env python3
"""Screen the first dry jump against the verified Piranha collision window."""

import argparse
from collections import Counter
import json
from pathlib import Path
import sys


ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "experiments/E367-four-two-open-tall-pipe-release"))
import release


model, shelf, carry = release.model, release.shelf, release.carry
OUT = ROOT / "local/experiments/E369"
FIRST, LAST_LAUNCH, LAST_PLANT, PACE_FRAME = 7101, 7116, 7132, 7152
FIRST_BUDGET, CARRY_BUDGET, WIDTH = 12_000_000, 24_000_000, 450_000
PLANT_X = 1256


def incoming_player(old, pad):
    grounded = old.state == 0
    a = bool(pad & 128)
    launch = grounded and a and not old.previous_a
    motion = shelf.steer(old.motion, pad & 127, grounded, launch, old.sides)
    x = (old.x + motion[0]) // 16
    if grounded and not launch:
        return x, old.y
    if launch:
        return x, old.y - (5 if old.motion[2] >= 25 else 4)
    return x, old.y + old.vy + (old.force + old.fraction) // 256


def box(x, y, offsets):
    return tuple(value + offset for value, offset in zip((x, y, x, y), offsets))


def plant_contact(frame, player_x, player_y, camera, plant_y):
    if frame > LAST_PLANT:
        return None
    if frame % 2 == 0:
        return False
    # All four edges must be in the stock on-screen, nonwrapping range.
    if not (16 <= player_x - camera <= 224 and 16 <= player_y <= 175
            and 16 <= PLANT_X - camera <= 224):
        return None
    return (PLANT_X + 3 <= player_x + 13
            and player_x + 3 <= PLANT_X + 13
            and plant_y + 14 <= player_y + 32
            and player_y + 20 <= plant_y + 20)


def native_trials(folder):
    receipt = carry.load(folder / "run.json")
    trace = folder / "trace.csv"
    assert receipt["status"] == "complete"
    assert carry.digest(trace) == receipt["outputs_sha256"]["trace.csv"]
    rows = {}
    for name, frame, ram in carry.observed(folder):
        if "-east-" in name and 7100 <= frame <= LAST_PLANT:
            rows.setdefault(name, {})[frame] = ram
    return rows, carry.digest(trace)


def check_boxes(previous, current, after, frame, plant_y):
    small_x, small_y = incoming_player(previous, current[0x6FC])
    camera = carry.camera(current)
    assert current[0x754] == 1 and current[0x499] == 1
    assert current[0x09] % 2 == (frame + 1) % 2
    assert tuple(current[0x4AC:0x4B0]) == box(small_x - camera, small_y, (3, 20, 13, 32)), frame
    assert (current[0x10], current[0x17], current[0x6F] * 256 + current[0x88]) == (1, 13, PLANT_X)
    assert current[0x49B] == 9 and current[0x3D9] == 0
    assert tuple(current[0x4B4:0x4B8]) == box(PLANT_X - camera, plant_y, (3, 14, 13, 20)), frame
    if carry.live(current):
        assert after == shelf.observed(current), frame
    return plant_contact(frame, small_x, small_y, camera, plant_y)


def controls():
    sources, proof = release.starting_states()
    assert len(sources) == 1
    label, (root, tiles) = next(iter(sources.items()))
    shelf.TARGET = release.TARGET
    movie = release.PREVIOUS / "candidates/under-plant.fm2"
    pins, _ = carry.pin_samples(movie, release.ARCHIVE / "fceux-under-plant-001")
    assert (pins[7100][0x09], pins[7100][0xD0], pins[7100][0xA1], pins[7100][0x59]) == (45, 72, 0, 255)
    assert pins[7100][0x78B] == 12
    y_before = {}
    for frame in range(FIRST, LAST_PLANT + 1):
        a, b = pins[frame - 1], pins[frame]
        y_before[frame] = a[0xD0]
        expected_y = 72 + max(0, (frame - 7110) // 2)
        assert b[0xD0] == expected_y
        assert (b[0xA1], b[0x59]) == ((0, 255) if frame < 7112 else (1, 1))
        before = shelf.observed(a)
        after = model.move(tiles, before, b[0x6FC])
        assert check_boxes(before, b, after, frame, y_before[frame]) is False

    archived, digest = native_trials(release.ARCHIVE / "release-001")
    tested = deaths = 0
    for name, observations in archived.items():
        for frame in range(FIRST, LAST_PLANT + 1):
            if frame not in observations or not carry.live(observations[frame - 1]):
                break
            a, b = observations[frame - 1], observations[frame]
            assert a[0xD0] == y_before[frame]
            before = shelf.observed(a)
            after = model.move(tiles, before, b[0x6FC])
            hit = check_boxes(before, b, after, frame, y_before[frame])
            died = b[0x0E] == 11
            assert hit is died, (name, frame, hit, b[0x0E])
            tested += 1
            deaths += died
    assert tested and deaths
    return label, root, tiles, y_before, dict(
        support=proof, pinned_box_updates=len(y_before), native_box_updates=tested,
        native_deaths=deaths, native_histories=len(archived), native_trace_sha256=digest,
    )


def qualifies(state, frame, counts):
    remaining = PACE_FRAME - frame
    if state.x + model.maximum_motion(state.motion[0], remaining) < release.TARGET:
        counts["pace"] += 1
        return False
    if not model.camera_possible(state, remaining):
        counts["camera"] += 1
        return False
    return True


def ground_prefixes(label, root, tiles):
    expected = carry.load(release.OUT / "ground.json")["results"][label]["layers"]
    active = {root: b""}
    prefixes = {}
    counts = Counter()
    for frame, recorded in zip(range(FIRST, LAST_LAUNCH + 1), expected, strict=True):
        prefixes[frame] = active
        upcoming = {}
        for state, path in active.items():
            for pad in model.GROUND:
                counts["advances"] += 1
                current = model.move(tiles, state, pad)
                assert (current.state, current.y) == (0, 80)
                if qualifies(current, frame, counts):
                    upcoming.setdefault(current, path + bytes((pad,)))
        assert len(upcoming) == recorded["states"], (frame, len(upcoming), recorded)
        active = upcoming
    assert not active
    return prefixes, dict(counts)


def advance_layer(frame, active, tiles, y_before, counts, total, budget, launch=False):
    upcoming = {}
    for old, path in active.items():
        masks = ((pad | 128 for pad in model.GROUND) if launch else model.options(old.state == 0))
        for pad in masks:
            if total["advances"] >= budget:
                return upcoming, "move cap"
            total["advances"] += 1
            counts["advances"] += 1
            try:
                current = model.move(tiles, old, pad)
            except model.TerrainChange:
                counts["mutable"] += 1
                continue
            except KeyError:
                counts["outside"] += 1
                continue
            if frame <= LAST_PLANT:
                px, py = incoming_player(old, pad)
                hit = plant_contact(frame, px, py, current.camera, y_before[frame])
                if hit:
                    counts["plant"] += 1
                    continue
                if hit is None:
                    counts["uncertain"] += 1
            if qualifies(current, frame, counts):
                upcoming.setdefault(current, path + bytes((pad,)))
            if len(upcoming) > WIDTH:
                return upcoming, "layer cap"
    return upcoming, None


def search(label, root, tiles, y_before, proof):
    prefixes, ground = ground_prefixes(label, root, tiles)
    early_total, carry_total = Counter(), Counter()
    cohorts, finals, survivors = {}, {}, {}
    for launch, prefixes_at_date in prefixes.items():
        active, counts, layers = prefixes_at_date, Counter(), []
        limit = None
        for frame in range(launch, launch + 3):
            active, limit = advance_layer(frame, active, tiles, y_before, counts,
                                          early_total, FIRST_BUDGET, launch=frame == launch)
            layers.append([frame, len(active)])
            if limit or not active:
                break
        cohorts[launch] = dict(prefixes=len(prefixes_at_date), early_layers=layers,
                               early_counts=dict(counts), early_limit=limit)
        if active and not limit:
            survivors[launch] = active

    for launch, active in survivors.items():
        counts, layers = Counter(), []
        limit = None
        for frame in range(launch + 3, PACE_FRAME + 1):
            active, limit = advance_layer(frame, active, tiles, y_before, counts,
                                          carry_total, CARRY_BUDGET)
            layers.append([frame, len(active)])
            if frame == PACE_FRAME:
                for state, path in active.items():
                    if state.motion[0] == 40 and state.x // 16 - state.camera >= shelf.SEPARATION:
                        finals.setdefault(state, dict(model.position_summary(frame, state),
                                                      launch=launch, pads=list(path)))
            if limit or not active:
                break
        cohorts[launch].update(carry_layers=layers, carry_counts=dict(counts), carry_limit=limit)
    outcomes = sorted(finals.values(), key=lambda row: (row["camera"], -row["x"]))
    return dict(controls=proof, ground=ground, cohorts=cohorts, first=dict(early_total),
                carry=dict(carry_total), qualifying_count=len(outcomes), qualifying=outcomes[:4])


def compact(result, proof):
    assert result["controls"] == proof
    control = {key: value for key, value in proof.items() if key != "support"}
    control["pinned_sources"] = {
        label: {key: row[key] for key in ("movie_sha256", "trace_sha256", "matched_updates")}
        for label, row in proof["support"].items()
    }
    cohorts, totals = {}, Counter()
    for launch, supplied in sorted(result["cohorts"].items()):
        row = dict(supplied)
        totals.update(row["early_counts"])
        cohorts[launch] = row
    assert totals["advances"] == result["first"]["advances"]
    return dict(controls=control, ground=result["ground"], first=totals, cohorts=cohorts,
                carry=result["carry"], qualifying_count=result["qualifying_count"],
                qualifying=result["qualifying"])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("check", "search", "report"))
    options = parser.parse_args()
    label, root, tiles, y_before, proof = controls()
    if options.stage == "check":
        result = proof
    elif options.stage == "search":
        result = search(label, root, tiles, y_before, proof)
    else:
        result = compact(carry.load(OUT / "search.json"), proof)
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
