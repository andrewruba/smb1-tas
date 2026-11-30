#!/usr/bin/env python3
"""Compare dry 4-2 ground acceleration from the recorded second-strip phases."""

from collections import Counter
from functools import cache
from importlib.util import module_from_spec, spec_from_file_location
from itertools import product
import json
from pathlib import Path
import shutil


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = ROOT / "local/experiments/E496"
E489 = HERE.parent / "E489-four-two-post-bump-strip"
E492 = HERE.parent / "E492-four-two-post-reset-floor-restart"
E492_MOVIE = E492 / "candidates/second-strip-floor-restart.fm2"
E492_TRACE = OUT.parent / "E492/fceux-restart"
RESET, FLOOR, LAST_HELD, PACE, BRIDGE, SHORE = 6938, 6949, 6953, 6971, 6982, 7055
GAP, MIN_X, MAX_X = 122, 848 * 16, 900 * 16
RIGHT_B, BOTH_B = 65, 67
CHECKS, LAYER_LIMIT = 12_000_000, 125_000

spec = spec_from_file_location("e492", E492 / "restart.py")
prior = module_from_spec(spec)
spec.loader.exec_module(prior)
carry, window = prior.carry, prior.window


def tile(ram, x, y):
    column = x // 16 % 32
    base = 0x500 if column < 16 else 0x5D0
    return ram[base + column % 16 + y - 32]


def dry(ram):
    return carry.live(ram) and (ram[0xCE], ram[0x1D], ram[0x490], ram[0x754], ram[0x723], ram[0x3A1]) == (
        176, 0, 255, 1, 0, 0)


def verify_dry(tape):
    for f in range(FLOOR, PACE + 1):
        row = tape[f]
        assert dry(row) and row[0x785] == max(0, RESET + 16 - f)
        assert row[0x785] or row[0x755] >= 112
        for x in range(848, 913, 16):
            assert tile(row, x, 176) == tile(row, x, 192) == 0
        for x in range(848, 897, 16):
            assert tile(row, x, 208) == 0x54
        if f == FLOOR:
            continue
        earlier = tape[f - 1]
        x, motion = window.motion(earlier)
        after = prior.trajectory(True, False, motion, row[0x6FC])
        end = x + after[0]
        assert (end, after) == window.motion(row)
        saved = 0 if row[0x785] else end // 16 - x // 16
        assert carry.camera(row) == carry.camera(earlier) + saved


def original():
    witness = carry.load(E492 / "evidence.json")["pinned"]
    rows, sha = carry.pin_samples(E492_MOVIE, E492_TRACE)
    assert (sha, carry.digest(E492_MOVIE)) == (witness["trace_sha256"], witness["sha256"])
    verify_dry(rows)
    assert (carry.x16(rows[PACE]), carry.x16(rows[SHORE])) == (14375, 17735)
    return rows, dict(movie_sha256=witness["sha256"], trace_sha256=sha,
                      hold=carry.pose(LAST_HELD, rows[LAST_HELD]), pace=carry.pose(PACE, rows[PACE]),
                      shore=carry.pose(SHORE, rows[SHORE]))


def archived():
    evidence = carry.load(E489 / "evidence.json")
    toolchain = carry.load(ROOT / "toolchain.json")
    selected, archived_roots, coverage = {}, {}, {}
    for batch, proof in (("opening", "opening"), ("recover", "recovery")):
        path = OUT.parent / "E489" / batch
        receipt = carry.load(path / "run.json")
        sha = carry.digest(path / "trace.csv")
        assert receipt["status"] == "complete" and receipt["counters"]["control_replays"] == 1
        assert receipt["hashes_sha256"]["rom"] == toolchain["baseline"]["rom_file_sha256"]
        assert receipt["hashes_sha256"]["movie"] == evidence["root"]["movie_sha256"]
        assert sha == receipt["outputs_sha256"]["trace.csv"] == evidence[proof]["trace_sha256"]
        all_cases = {}
        for name, f, ram in carry.observed(path):
            all_cases.setdefault(name, {})[f] = ram
        assert len(all_cases) == evidence[proof]["trials"] + 1
        counts = Counter()
        for name, tape in all_cases.items():
            reset = tape[RESET]
            cam = carry.camera(reset)
            if cam not in (739, 740) or (reset[0x785], reset[0x57], reset[0xCE]) != (16, 0, 132):
                continue
            if not all(dry(tape[f]) for f in range(FLOOR, PACE + 1)):
                continue
            verify_dry(tape)
            movie = path / "candidates" / f"{name}.fm2"
            movie_sha = carry.digest(movie)
            assert movie_sha == receipt["candidate_sha256"][movie.name]
            x, motion = window.motion(tape[FLOOR])
            key = cam, x, motion
            label = f"{batch}/{name}"
            archived_roots[label] = (movie, tape)
            selected.setdefault(key, label)
            if name == "prep-lb-6928x2-a0-both2-coast2":
                selected[key] = label
            counts[cam] += 1
        coverage[batch] = dict(trace_sha256=sha, native_floor_cases=dict(sorted(counts.items())))
    return selected, archived_roots, coverage


def fixed(phases, control):
    largest = {}
    matches = 0
    for (cam, x, motion), label in phases.items():
        earlier = x
        for f in range(FLOOR + 1, PACE + 1):
            pad = BOTH_B if f <= LAST_HELD else RIGHT_B
            motion = prior.trajectory(True, False, motion, pad)
            x += motion[0]
            if f == LAST_HELD:
                held = x
            if label == "recover/prep-lb-6928x2-a0-both2-coast2":
                assert (x, motion) == window.motion(control[f])
                scroll = 0 if f <= LAST_HELD else x // 16 - earlier // 16
                assert carry.camera(control[f]) - carry.camera(control[f - 1]) == scroll
                matches += 1
            earlier = x
        candidate = x, held, motion[0], label
        if cam not in largest or candidate > largest[cam]:
            largest[cam] = candidate
    assert matches == PACE - FLOOR
    return dict(best=largest, moves=len(phases)*(PACE-FLOOR), pinned_matches=matches)


def exhaustive(phases, control):
    preferred = (BOTH_B, RIGHT_B)
    effective = tuple(window.choices(True).values())
    pads = {f: tuple(sorted(effective, key=lambda p: (p != preferred[f > LAST_HELD], p)))
            for f in range(FLOOR + 1, PACE + 1)}

    @cache
    def advances(motion, order):
        return tuple({prior.trajectory(True, False, motion, pad): pad for pad in reversed(order)}.items())

    # Before release the index is the held camera X. From the last held
    # sample onward it is the fixed integer separation at ground level.
    active = {}
    for (cam, x, motion), label in phases.items():
        key = cam, motion
        if key not in active or x > active[key][0]:
            active[key] = x, label, b""
    work, held, layers, raw40 = 0, {}, {}, {}
    for f in range(FLOOR + 1, PACE + 1):
        following = {}
        for (anchor, motion), (x, label, path) in active.items():
            transitions = advances(motion, pads[f])
            work += len(pads[f])
            for after, pad in transitions:
                speed = after[0]
                if speed < 0:
                    continue
                end = x + speed
                assert MIN_X <= end <= MAX_X
                key_anchor = end // 16 - anchor if f == LAST_HELD else anchor
                if f == LAST_HELD:
                    held[anchor] = max(held.get(anchor, 0), end)
                if f >= LAST_HELD and key_anchor < GAP:
                    continue
                if speed == 40:
                    raw40.setdefault(key_anchor, f)
                key = key_anchor, after
                if key not in following or end > following[key][0]:
                    following[key] = end, label, path + bytes((pad,))
        active = following
        layers[f] = len(active)
        assert work <= CHECKS and len(active) <= LAYER_LIMIT

    leaders, best_by_gap = {}, {}
    baseline = carry.x16(control[PACE])
    for (gap, motion), (x, label, path) in active.items():
        if motion[0] != 40:
            continue
        summary = (x, label, list(path))
        if gap not in best_by_gap or summary > best_by_gap[gap]:
            best_by_gap[gap] = summary
        if x > baseline or (x == baseline and gap > GAP):
            earlier = leaders.get(label)
            if earlier is None or (gap, x) > earlier[:2]:
                leaders[label] = (gap, x, path)
    chosen = sorted(leaders.items(), key=lambda item: (*item[1][:2], item[0]), reverse=True)[:3]
    assert best_by_gap and best_by_gap[GAP][0] >= baseline
    return chosen, dict(moves=work, layers=layers, max_held_x16=held, earliest_raw40=raw40,
                        best_6971_raw40=best_by_gap,
                        cap_6975_x16={gap: item[0] + 40*4 for gap, item in best_by_gap.items()})


def lift_checks(chosen, sources, control):
    carry.OUT = OUT
    replays, winners = [], []
    budget = 0
    for number, (source, (_, _, prefix)) in enumerate(chosen, 1):
        movie, trace = sources[source]
        plans = {}
        for launch, hold in product(range(6971, 6976), (15, 17)):
            pads = [RIGHT_B] * (SHORE-FLOOR)
            for f in range(FLOOR + 1, min(launch, PACE + 1)):
                pads[f - FLOOR - 1] = prefix[f - FLOOR - 1]
            for f in range(launch, launch + hold):
                pads[f - FLOOR - 1] |= 128
            plans[f"j{launch}-a{hold}"] = tuple(map(window.controller_text, pads))
        job = carry.job_for(movie, FLOOR, SHORE, plans.items(), ((FLOOR, SHORE),))
        budget += job["limits"]["max_emulated_frames"]
        assert budget <= 25_000
        observed, receipt = carry.batch(f"lift-{number}", movie, job, True)
        baseline = observed.pop("baseline")
        assert all(baseline[f] == trace[f] for f in range(FLOOR, BRIDGE+1))
        dry_shores = 0
        for name, rows in observed.items():
            assert rows[FLOOR] == trace[FLOOR]
            if not dry(rows[SHORE]) or rows[SHORE][0x57] != 40:
                continue
            dry_shores += 1
            x = carry.x16(rows[SHORE])
            gap = x // 16 - carry.camera(rows[SHORE])
            if gap >= GAP and x >= carry.x16(control[SHORE]) and (x, gap) != (carry.x16(control[SHORE]), GAP):
                winners.append((gap, x, number, name, rows, receipt))
        replay = {key: value for key, value in receipt.items() if key != "candidates"}
        replays.append(replay | dict(source=source, dry_shores=dry_shores))

    pinned = None
    if winners:
        gap, x, _, name, rows, receipt = max(winners, key=lambda item: item[:4])
        movie = OUT / receipt["batch"] / "candidates" / f"{name}.fm2"
        assert carry.digest(movie) == receipt["candidates"][movie.name]
        window.OUT, window.FIRST, window.LAST = OUT, FLOOR, SHORE
        samples, sha = window.pin(movie, "floor-restart")
        assert samples == rows
        selected = HERE / "candidates/adjacent-floor-restart.fm2"
        selected.parent.mkdir(exist_ok=True)
        shutil.copyfile(movie, selected)
        pinned = dict(movie=selected.relative_to(HERE).as_posix(), movie_sha256=carry.digest(selected),
                      trace_sha256=sha, matched_samples=len(samples), gap=gap, x16=x,
                      observations=[carry.pose(f, samples[f]) for f in (LAST_HELD, PACE, BRIDGE, SHORE)])
    return replays, pinned


def run():
    control, proof = original()
    roots, sources, coverage = archived()
    counts = Counter(cam for cam, _, _ in roots)
    fixed_result = fixed(roots, control)
    chosen, modeled = exhaustive(roots, control)
    replays, pinned = lift_checks(chosen, sources, control)
    return dict(control=proof, archives=coverage, distinct_ground_phases=dict(sorted(counts.items())),
                archive_matched_movements=(PACE - FLOOR)*len(sources), fixed_e492_inputs=fixed_result,
                model=modeled, native=replays, pinned=pinned)


if __name__ == "__main__":
    print(json.dumps(run(), indent=2))
