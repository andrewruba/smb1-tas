#!/usr/bin/env python3
"""Compare the stock 4-2 vertical lift's top and side contacts."""

from collections import Counter
import csv
import importlib.util
from itertools import product
import json
from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
LOCAL = ROOT / "local/experiments"
OUT = LOCAL / "E508"
E500 = HERE.parent / "E500-four-two-before-second-strip-reset"
MOVIE = E500 / "candidates/second-strip-gap123.fm2"
FIRST, SHORE, LAST = 6972, 7055, 7059
WINDOWS = ((FIRST, 7008), (7016, 7022), (7054, LAST))
CANDIDATE = HERE / "candidates/lift-side-gap129.fm2"
SELECTED = "release-6977-f6984-both2"

spec = importlib.util.spec_from_file_location("e508_restart", HERE.parent / "E501-four-two-last-brick-restart/restart.py")
restart = importlib.util.module_from_spec(spec)
spec.loader.exec_module(restart)
audit, carry, vine = restart.audit, restart.carry, restart.vine
carry.OUT = OUT


def controls():
    entries = carry.load(E500 / "evidence.json")["refined"]["pinned"]
    proof = next(e for e in entries if e["movie"] == "candidates/second-strip-gap123.fm2")
    rows, sha = carry.pin_samples(MOVIE, LOCAL / "E500/fceux-gap123")
    assert (carry.digest(MOVIE), sha) == (proof["sha256"], proof["trace_sha256"])
    for file, expected in audit.GAME_SOURCE.items():
        assert carry.digest(audit.GAME_DIR / file) == expected
    assert (carry.x16(rows[FIRST]), carry.camera(rows[FIRST]), rows[FIRST][0xCE], rows[FIRST][0x57]) == (14422, 778, 176, 40)
    assert all(carry.live(rows[f]) and carry.x16(rows[f]) == 14422 + 40 * (f - FIRST)
               and carry.x16(rows[f]) // 16 - carry.camera(rows[f]) == 123
               and not rows[f][0x3A1] and not rows[f][0x723] for f in range(FIRST, LAST + 1))
    assert [f for f in range(FIRST, 7008) if vine.lift_support(rows[f])] == [6997, 6998]
    assert all(vine.lift_index(rows[f]) == 3 for f in range(FIRST, LAST+1))
    return rows, dict(movie_sha256=proof["sha256"], trace_sha256=sha, shore=carry.pose(SHORE, rows[SHORE]),
                      lift={f: carry.pose(f, rows[f]) for f in (6983, 6984, 6997, 6998, 6999)})


def restore_a(masks, f, pressed):
    offset = f - FIRST - 1
    masks[offset] = masks[offset][:-1] + ("A" if pressed else ".")


def release_cases():
    base = vine.controller(MOVIE)[FIRST:LAST]
    for f in range(6977, 6986):
        masks = list(base)
        restore_a(masks, 6982, True)
        restore_a(masks, f, False)
        yield f"release-{f}", tuple(masks)


def direction_cases(roots, releases):
    for pivot, root, _ in roots:
        for f, width, (label, mask) in product(range(pivot-2, pivot+3), (1, 2, 3),
                                               (("left", carry.BRAKE), ("both", carry.BOTH), ("coast", carry.NEUTRAL))):
            masks = list(releases[root])
            for k in range(f - FIRST - 1, f - FIRST - 1 + width):
                masks[k] = mask[:-1] + masks[k][-1]
            yield f"{root}-f{f}-{label}{width}", tuple(masks)


def analyze(cases, rows, limit, name):
    job = carry.job_for(MOVIE, FIRST, LAST, cases, WINDOWS)
    assert len(job["trials"]) <= limit
    data, receipt = carry.batch(name, MOVIE, job, True)
    assert data.pop("baseline") == {f: rows[f] for a, b in WINDOWS for f in range(a, b+1)}
    observations, stops, near = {}, [], []
    stats = Counter()
    winning = []
    for trial, samples in data.items():
        supports, contact = [], []
        for f, ram in samples.items():
            if not carry.live(ram):
                continue
            assert not ram[0x3A1]
            if vine.lift_support(ram):
                supports.append(f)
                stats["top_support_samples"] += 1
                if f-1 in samples and carry.x16(ram)-carry.x16(samples[f-1]) == carry.signed(ram[0x57]):
                    stats["top_support_ordinary_x"] += 1
            if f-1 not in samples or not 6981 <= f <= 6999:
                continue
            previous = samples[f-1]
            x = carry.x16(ram)
            if ram[0x785] == 16 and not previous[0x785] and ram[0x57] == 0 and 921*16 <= x <= 991*16:
                contact.append(f)
                stops.append((f, trial, ram))
                stats["first_lift_side_stops"] += 1
            elif not ram[0x785] and sincedx(ram, previous) > 40:
                stats["free_forward_steps_above_cap"] += 1
            if 925*16 <= x <= 932*16 and not ram[0x785] and vine.lift_index(ram) == 3:
                distance = abs(ram[0xCE] - (ram[0xCF+3] - 32))
                near.append((distance, -x, f, trial, ram))
        shore = samples[SHORE]
        gain = sincedx(shore, rows[SHORE])
        gap = carry.x16(shore) // 16 - carry.camera(shore)
        plant_free = all(not vine.previous.plant_slots(ram) for f, ram in samples.items() if f >= SHORE)
        if (carry.live(shore) and (shore[0x57], shore[0x1D], shore[0xCE]) == (40, 0, 176) and plant_free
                and gain >= 0 and (gain or gap >= 124)):
            winning.append(trial)
        observations[trial] = dict(supports=supports, side_stops=contact, shore_x16=carry.x16(shore),
                                   gain_x16=gain, shore_gap=gap, plant_free=plant_free,
                                   shore_raw=carry.signed(shore[0x57]), shore_y=shore[0xCE],
                                   actual_vine=any(vine.bump(ram) for ram in samples.values()))
    return data, receipt, observations, stops, near, stats, winning


def sincedx(current, earlier):
    return carry.x16(current) - carry.x16(earlier)


def pace_bound(rows):
    poses = {f: carry.x16(rows[f]) + 16 + restart.generous_recovery(SHORE-f, 255) for f in range(6981, 7000)}
    best = max(poses.values())
    return dict(dates=len(poses), best_shore_x16=best, behind_shore_x16=carry.x16(rows[SHORE])-best)


def summarized(receipt, observations, stops, stats, winning):
    return dict(receipt={k: v for k, v in receipt.items() if k != "candidates"}, stats=dict(stats),
                best_shore_x16=max(o["shore_x16"] for o in observations.values()),
                best_shore_gap=max(o["shore_gap"] for o in observations.values()),
                first_stops=dict(sorted(Counter(f for f, _, _ in stops).items())), qualifying=winning)


def pin_side_contact(native, receipt):
    fceux = OUT / "fceux-lift-side"
    rows, trace_sha = carry.pin_samples(CANDIDATE, fceux)
    sha = carry.digest(CANDIDATE)
    assert sha == receipt["candidates"][SELECTED + ".fm2"]
    assert all(rows[f] == ram for f, ram in native.items())
    assert not any(ram[0x3A1] for ram in rows.values())
    with (fceux / "hooks.csv").open(newline="") as stream:
        side = [row for row in csv.DictReader(stream) if row["frame"] == "6983" and row["site"] == "impede"]
    assert len(side) == 1 and side[0]["cpu_x"] == side[0]["object_offset"] == "3"
    return dict(trial=SELECTED, movie_sha256=sha, trace_sha256=trace_sha,
                matching_native_samples=len(native), first_correction={k: int(side[0][k]) for k in
                    ("frame", "cpu_x", "object_offset", "s0", "speed", "scroll")},
                points=[carry.pose(f, rows[f]) for f in (6982, 6983, 6984, 6985, 6998, SHORE)])


def main():
    rows, control = controls()
    releases = dict(release_cases())
    _, receipt, observations, stops, near, counts, winners = analyze(releases.items(), rows, 9, "release")
    closest = min(near)
    choices = [(f, name, ram) for f, name, ram in sorted(stops)[:1]]
    if closest[3] not in {name for _, name, _ in choices}:
        choices.append(closest[-3:])
    release = summarized(receipt, observations, stops, counts, winners) | dict(trials=observations)
    later_data, later_receipt, observations, stops, _, counts, winners = analyze(
        direction_cases(choices, releases), rows, 90, "direction"
    )
    assert receipt["advances"]+later_receipt["advances"] <= 25_000
    direction = summarized(later_receipt, observations, stops, counts, winners)
    pinned = pin_side_contact(later_data[SELECTED], later_receipt)
    print(json.dumps(dict(control=control, optimistic=pace_bound(rows), release=release, direction=direction, pinned=pinned,
                          pulse_roots=[carry.pose(f, ram) | {"trial": name} for f, name, ram in choices]), indent=2))


if __name__ == "__main__":
    main()
