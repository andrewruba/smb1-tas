#!/usr/bin/env python3
"""Check ordinary 4-2 brick contacts on the plant-free E495 route."""

from collections import Counter
from functools import lru_cache
import importlib.util
from itertools import product
import json
from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = ROOT / "local/experiments/E501"
E495 = HERE.parent / "E495-four-two-gap-122-vine"
MOVIE = E495 / "candidates/plant-free-cap.fm2"
SELECTED = "tall-7095-a15"
SELECTED_MOVIE = HERE / "candidates/last-brick-support.fm2"
FIRST, LAST, END = 7094, 7160, 7163
MIN_BRICK_X, MAX_BRICK_X = 1266 * 16, 1314 * 16 + 15
FRICTION, FORCE_MASK, RAW_CAP, PIXEL = 456, 255, 40, 16
WINDOWS = ((FIRST, FIRST), (7116, END))


def repository_module(name, file):
    spec = importlib.util.spec_from_file_location(name, HERE.parent / file)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


vine = repository_module("e501_vine", "E495-four-two-gap-122-vine/vine.py")
audit = repository_module("e501_audit", "E222-four-two-post-bridge-stop/audit.py")
carry = vine.carry
carry.OUT = OUT


def controls():
    proof = carry.load(E495 / "evidence.json")["pinned"]
    frames, sha = carry.pin_samples(MOVIE, vine.OUT / "fceux-plant-free-cap")
    assert (carry.digest(MOVIE), sha) == (proof["movie_sha256"], proof["trace_sha256"])
    game = {file: carry.digest(audit.GAME_DIR / file) for file in audit.GAME_SOURCE}
    assert game == audit.GAME_SOURCE
    assert (carry.x16(frames[FIRST]), carry.camera(frames[FIRST]),
            frames[FIRST][0x1D], frames[FIRST][0x57]) == (19295, 1083, 0, RAW_CAP)
    assert all(carry.x16(frames[f]) == carry.x16(frames[FIRST]) + RAW_CAP * (f - FIRST)
               and carry.x16(frames[f]) // 16 - carry.camera(frames[f]) == 122
               and not vine.previous.plant_slots(frames[f]) for f in range(FIRST, END + 1))
    tiles = {f"{x},{y}": audit.tile(frames[7125], x, y)
             for x, y in product(range(1264, 1329, 16), range(96, 161, 16))}
    assert tiles["1280,144"] and tiles["1296,144"] and tiles["1312,144"] == 0
    return frames, dict(movie_sha256=proof["movie_sha256"], trace_sha256=sha,
                        ground=carry.pose(FIRST, frames[FIRST]), source_files=game, tiles=tiles)


@lru_cache(maxsize=None)
def generous_recovery(updates, combined):
    if not updates:
        return 0
    advanced = min(RAW_CAP * 256 + FORCE_MASK, combined + FRICTION)
    step = advanced // 256
    straight = step + generous_recovery(updates - 1, advanced)
    kick = max(PIXEL, step - PIXEL) + generous_recovery(updates - 1, FORCE_MASK)
    return max(straight, kick)


def pace_bound(control):
    rows = []
    for f in range(FIRST + 1, LAST):
        incoming = min(carry.x16(control[f]), MAX_BRICK_X)
        if incoming < MIN_BRICK_X:
            continue
        recovery = generous_recovery(LAST - f, FORCE_MASK)
        rows.append(dict(frame=f, incoming_x16=incoming, generous_reset_x16=incoming + PIXEL,
                         projected_x16=incoming + PIXEL + recovery))
    best = max(rows, key=lambda row: (row["projected_x16"], -row["frame"]))
    assert best["projected_x16"] < vine.previous.MOUTH
    return dict(eligible_dates=len(rows), dates=[rows[0]["frame"], rows[-1]["frame"]], best=best,
                short_x16=vine.previous.MOUTH-best["projected_x16"],
                repeat_reset_states=generous_recovery.cache_info().currsize)


def tall_cases():
    for launch, hold in product(range(7095, 7099), range(9, 19)):
        yield f"tall-{launch}-a{hold}", carry.route(FIRST, END, ((launch, hold),))


def native(name, cases, control, limit):
    job = carry.job_for(MOVIE, FIRST, END, cases, WINDOWS)
    assert len(job["trials"]) <= limit
    data, receipt = carry.batch(name, MOVIE, job, True)
    assert data.pop("baseline") == {f: control[f] for a, b in WINDOWS for f in range(a, b+1)}
    return data, receipt


def near_brick(ram):
    return vine.previous.safe(ram) and MIN_BRICK_X - PIXEL <= carry.x16(ram) <= MAX_BRICK_X + PIXEL


def compare(data):
    stops, roofs, choices = [], [], []
    holds, best_safe = [], []
    for name, frames in data.items():
        prior = None
        for f, ram in frames.items():
            if f <= LAST and vine.previous.safe(ram):
                best_safe.append((carry.x16(ram), f, name, ram))
                gap = carry.x16(ram) // 16 - carry.camera(ram)
                if gap > 122:
                    holds.append((gap, f, name, ram))
            if near_brick(ram):
                row = f, name, ram
                y = ram[0xCE]
                if prior and not prior[0x785] and ram[0x785] == 16 and ram[0x57] == 0:
                    stops.append(row)
                    choices.append((0, abs(y - 112), *row))
                elif y == 112 and ram[0x1D] == 0 and 1268 * 16 <= carry.x16(ram) < 1311 * 16:
                    roofs.append(row)
                    choices.append((1, abs(y - 112), *row))
                elif 100 <= y <= 143:
                    choices.append((2, abs(y - 112), *row))
            prior = ram
    best_hold = max(holds, key=lambda p: (p[0], carry.x16(p[3]), -p[1], p[2]), default=None)
    best = max(best_safe, key=lambda p: (p[0], -p[1], p[2]), default=None)

    def point(row):
        _, f, name, ram = row
        return carry.pose(f, ram) | dict(trial=name)

    chosen = {}
    for priority, distance, f, name, ram in sorted(choices):
        key = (priority, f, carry.x16(ram), ram[0xCE], ram[0x1D])
        if name not in {p[1] for p in chosen.values()}:
            chosen.setdefault(key, (f, name, ram))
    return list(chosen.values())[:3], dict(
        resets=len(stops), reset_dates=dict(sorted(Counter(f for f, _, _ in stops).items())),
        roof_samples=len(roofs), best_gap=point(best_hold) if best_hold else None,
        best_safe=point(best) if best else None,
        first_resets=[carry.pose(f, ram) | dict(trial=name) for f, name, ram in stops[:10]],
        ground_or_air_queries=len(choices),
    )


def direction_cases(picks):
    for f, root, _ in picks:
        _, launch, held = root.split("-")
        jump = (int(launch), int(held[1:]))
        for start, length, (label, mask) in product(range(f - 2, f + 3), (1, 2, 3),
                                                   (("left", carry.BRAKE), ("both", carry.BOTH), ("coast", carry.NEUTRAL))):
            inputs = carry.route(FIRST, END, (jump,), ((start, start + length - 1, mask),))
            yield f"{root}-d{start}-{label}{length}", inputs


def pin_support(native_rows, receipt):
    digest = carry.digest(SELECTED_MOVIE)
    assert digest == receipt["candidates"][f"{SELECTED}.fm2"]
    rows, sha = carry.pin_samples(SELECTED_MOVIE, OUT / "fceux-last-brick-support")
    assert all(rows[f] == state for f, state in native_rows.items())
    assert not any(vine.previous.plant_slots(state) for state in rows.values())
    assert (carry.x16(rows[7135]), rows[7135][0xCE], rows[7135][0x1D],
            rows[7135][0x57], rows[7135][0x785]) == (20935, 112, 0, 40, 0)
    return dict(movie_sha256=digest, trace_sha256=sha, matching_native_samples=len(native_rows),
                support=carry.pose(7135, rows[7135]))


def main():
    control, root = controls()
    bound = pace_bound(control)
    data, short_receipt = native("short", tall_cases(), control, 40)
    picks, short = compare(data)
    pulses, pulse_receipt = native("pulses", direction_cases(picks), control, 135)
    _, braking = compare(pulses)
    assert short_receipt["advances"] + pulse_receipt["advances"] <= 43000
    pinned = pin_support(data[SELECTED], short_receipt)
    for receipt in (short_receipt, pulse_receipt):
        receipt.pop("candidates")
    print(json.dumps(dict(control=root, bound=bound, short=short | dict(receipt=short_receipt),
                          pulses=braking | dict(receipt=pulse_receipt),
                          pulse_roots=[carry.pose(f, r) | dict(trial=n) for f, n, r in picks],
                          original_start_support=pinned), indent=2))


if __name__ == "__main__":
    main()
