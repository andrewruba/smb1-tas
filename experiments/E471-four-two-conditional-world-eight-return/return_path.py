#!/usr/bin/env python3
"""Measure stock NES World 8 pipe approaches from actual and conditional supports."""

from collections import Counter
from importlib.util import module_from_spec, spec_from_file_location
from itertools import product
import argparse
import json
from pathlib import Path
import shutil
import subprocess
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = ROOT / "local/experiments/E471"
E442 = HERE.parent / "E442-four-two-right-pipe-phase-restart"
spec = spec_from_file_location("return_restart", E442 / "restart.py")
restart = module_from_spec(spec)
spec.loader.exec_module(restart)
trim, stairs = restart.trim, restart.trim.stairs
trim.OUT = trim.floor.OUT = stairs.OUT = OUT
ACTUAL = trim.MOVIES["e122"]
EARLY = E442 / "candidates/early-right-pipe-return.fm2"
E278 = OUT.parent / "E278/native-001"
ARCHIVED_CASE = "b7602-3-d7630-1"
FIRST, LAST, DEADLINE, LATCH = 7659, 7712, 7710, 7711
LEFT, RIGHT, BOTH, A, DOWN = 66, 1, 67, 128, 4
LIMIT = 10_000_000


def terrain():
    digest = stairs.setup_terrain()
    source = ROOT / "local/experiments/E025/fresh-r000-001/columns.csv"
    columns = {int(row["world_column"]): bytes.fromhex(row["tiles_hex"])
               for row in stairs.rows(source) if row["visit"] == "10"}

    def tile(x, y):
        column = columns.get(x // 16)
        return column[(y - 32) // 16] if column and 32 <= y < 240 else 0

    assert (tile(800, 160), tile(816, 160)) == (0x10, 0x11)
    assert all(tile(x, 160) for x in (864, 880, 928, 944))
    return tile, digest


def mouth(state, tile):
    x = state.x // 16
    return (state.state == 0 and state.y == 128 and x % 256 < 0x60 and
            (tile(x + 3, state.y + 32), tile(x + 12, state.y + 32)) == (0x10, 0x11))


def middle_support(state):
    return state.state == 0 and state.y == 128 and 860 * 16 <= state.x < 910 * 16


def controls(tile, digest):
    ordinary, sha = trim.control("e122", 7657)
    early, esha = stairs.pinned(OUT.parent / "E442/fceux-early-carry-001", EARLY, 7654, 7940)
    coast = HERE.parent / "E434-four-two-west-return-subpixels/candidates/three-capped-coasts.fm2"
    phased, psha = stairs.pinned(OUT.parent / "E434/fceux-e311-001", coast, 7657, 7940)
    summary = dict(terrain_sha256=digest)
    for name, trace, start, end, trace_sha in (
        ("e122", ordinary, FIRST, DEADLINE, sha), ("e442", early, 7657, DEADLINE + 1, esha),
        ("e434", phased, FIRST, DEADLINE, psha),
    ):
        assert stairs.pose(trace[start]).state == 0
        for f in range(start + 1, end + 1):
            assert (trace[f][0x0E], trace[f][0x6D6], trace[f][0x723]) == (8, 6, 1)
            assert all(not flag for flag in trace[f][0x0F:0x15])
            guess = stairs.wall.step(stairs.pose(trace[f - 1]), trace[f][0x6FC])
            assert guess == stairs.pose(trace[f]), (name, f, guess, stairs.pose(trace[f]))
        entry = next(f for f in range(end + 1, LAST + 1) if trace[f][0x0E] == 3)
        assert trim.world_eight(trace[entry]) and trace[entry][0x6FC] == DOWN
        down = stairs.wall.step(stairs.pose(trace[entry - 1]), DOWN)
        assert mouth(down, tile) and down == stairs.pose(trace[entry]), (name, entry, down)
        summary[name] = dict(sha256=trace_sha, checked_movement=end - start, actual_latch=entry,
                             observed_down_x=down.x / 16, end_x=stairs.pose(trace[DEADLINE]).x / 16)
    return ordinary, early, summary


class Movement:
    def __init__(self, tile):
        self.tile = tile
        self.updates = 0

    def step(self, pose, pad):
        self.updates += 1
        assert self.updates <= LIMIT
        return stairs.wall.step(pose, pad)

    def first(self, pose, date, first, hold, prep):
        current, path = pose, {}
        for f in range(date + 1, DEADLINE + 1):
            raw = prep.get(f, LEFT) | (A if first and first <= f < first + hold else 0)
            if f == first and current.state != 0:
                return None
            current = self.step(current, raw)
            path[f] = raw
            if current.y >= 207:
                return None
            if middle_support(current):
                return f, current, path
        return None

    def second(self, support, wait, hold, deadline):
        landed, current, prefix = support
        launch = landed + wait
        path = prefix.copy()
        for f in range(landed + 1, deadline + 1):
            if f >= deadline - 2:
                down = self.step(current, DOWN)
                if mouth(down, self.tile):
                    path[f] = DOWN
                    return f, down, path
            if f == launch and current.state != 0:
                return None, current, None
            raw = LEFT | (A if launch <= f < launch + hold else 0)
            current = self.step(current, raw)
            if current.y >= 207:
                return None, current, None
            path[f] = raw
        return None, current, path


def ordinary_screen(engine, stock):
    original = {f: stock[f][0x6FC] for f in range(FIRST + 1, LATCH + 1)}
    best = {}
    supports = 0
    cases = [(None, 0, False)] + list(product(range(7667, 7672), (1, 2, 3, 5), (False, True)))
    for first, hold, turn in cases:
        prep = {first - 1: BOTH} if turn else {}
        support = engine.first(stairs.pose(stock[FIRST]), FIRST, first, hold, prep)
        if support is None:
            continue
        supports += 1
        results = []
        for wait, second_hold in product(range(1, 9), range(1, 4)):
            entry, after, path = engine.second(support, wait, second_hold, LATCH)
            if path is not None:
                results.append((entry or LATCH + 1, after.x, wait, second_hold, path))
        if results:
            entry, x, wait, second_hold, path = min(results)
            if entry == LATCH + 1:
                entry = None
                path[LATCH] = DOWN
            label = f"a{first or 0}-h{hold}-turn{int(turn)}"
            best[label] = dict(first=first, first_hold=hold, turn=turn, support=support[0], latch=entry,
                               x16=x, wait=wait, second_hold=second_hold, input=path)
    assert all(best[label]["input"] != original for label in best)
    ranked = sorted(best, key=lambda label: (best[label]["latch"] or LATCH + 1,
                                             best[label]["x16"], best[label]["support"]))
    preferred = []
    for label in ranked:
        descriptor = (best[label]["first"], best[label]["support"])
        if descriptor not in [item[0] for item in preferred]:
            preferred.append((descriptor, label))
    return {label: best[label] for _, label in preferred[:10]}, dict(
        tested_first=len(cases), middle_supports=supports,
        valid_recipes=sum(plan["latch"] is not None for plan in best.values()),
        best_by_support={label: {k: v for k, v in best[label].items() if k != "input"} for label in ranked[:10]})


def conditional(engine, stock, early):
    sections = {}
    for date, start_x, last_x, trace, anchor in ((7657, 938, 942, early, 7657),
                                                (7658, 934, 939, stock, 7659),
                                                (7659, 934, 938, stock, 7659)):
        ranges = {}
        root = stairs.pose(trace[anchor])
        assert (root.y, root.state, root.motion[0]) == (128, 0, -24)
        for force in (0, 20, 84, 236):
            openings, earliest, furthest = 0, None, None
            outcomes, modes = Counter(), Counter()
            for x16 in range(start_x * 16, last_x * 16 + 1):
                base = root._replace(x=x16, motion=(root.motion[0], force, *root.motion[2:]))
                found = None
                for mode, hold in product(("both", "right"), range(1, 6)):
                    prep = {date + 2: BOTH if mode == "both" else RIGHT}
                    support = engine.first(base, date, date + 3, hold, prep)
                    if not support:
                        continue
                    openings += 1
                    for wait, second_hold in product(range(1, 9), range(1, 4)):
                        entry, after, path = engine.second(support, wait, second_hold, DEADLINE)
                        if entry is None:
                            continue
                        candidate = dict(root_x=x16 / 16, middle=support[0], entry=entry, mouth_x=after.x / 16,
                                         force=force, preparation=mode, first_hold=hold, wait=wait,
                                         second_hold=second_hold, pad_sequence=list(path.values()))
                        if found is None or (entry, after.x) < (found["entry"], round(found["mouth_x"] * 16)):
                            found = candidate
                if found:
                    outcomes[found["entry"]] += 1
                    modes[found["preparation"]] += 1
                    if earliest is None or found["entry"] < earliest["entry"]:
                        earliest = found
                    furthest = found
            ranges[force] = dict(valid_positions=sum(outcomes.values()), middle_openings=openings,
                                 latch_dates=outcomes, preparation=modes, eastmost=furthest, earliest=earliest)
        sections[date] = ranges
    return sections


def native(selected, stock):
    if not selected:
        return None
    batches = {label: plan["input"] for label, plan in selected.items()}
    assert FIRST + (len(batches) + 2) * (LAST - FIRST) <= 12_000
    samples, proof = trim.replay("late-first", "e122", FIRST, batches, 12_000, stock)
    result = {}
    for label, rows in samples.items():
        if label == "baseline":
            continue
        plan = selected[label]
        latch = next((f for f in range(DEADLINE - 2, LAST + 1)
                      if rows[f][0x0E] == 3 and trim.world_eight(rows[f])), None)
        assert latch == plan["latch"], (label, latch, plan)
        if latch is not None:
            assert stairs.pose(rows[latch]).x == plan["x16"]
        for f in range(FIRST + 1, (latch or LATCH) + 1):
            assert rows[f][0x6FC] == plan["input"][f]
            guess = stairs.wall.step(stairs.pose(rows[f - 1]), rows[f][0x6FC])
            assert guess == stairs.pose(rows[f]), (label, f, guess, stairs.pose(rows[f]))
        landed = next(f for f in rows if middle_support(stairs.pose(rows[f])))
        assert landed == plan["support"]
        result[label] = dict(latch=latch, mouth_x=plan["x16"]/16 if latch else None,
                             middle=landed, bridge_x=stairs.pose(rows[DEADLINE]).x / 16,
                             bridge_y=rows[DEADLINE][0xCE], raw=stairs.pose(rows[DEADLINE]).motion[0])
    best = min(result, key=lambda label: (result[label]["latch"] or LATCH + 1, result[label]["bridge_x"]))
    score = result[best]
    if score["latch"] is not None and (score["latch"] <= DEADLINE or
                                       score["bridge_x"] < stairs.pose(stock[DEADLINE]).x / 16):
        movie = trim.floor.movie_for("late-first", best)
        pin, sha = restart.pinned_replay(movie, OUT / "pin-late-first", FIRST, 7940)
        assert all(pin[f] == ram for f, ram in samples[best].items())
        target = HERE / "candidates/late-first-return.fm2"
        target.parent.mkdir(exist_ok=True)
        shutil.copyfile(movie, target)
        playable = next(f for f, ram in pin.items() if trim.world_eight(ram) and ram[0x0E] == 8)
        score.update(pin=sha, movie_sha=trim.floor.digest(target), playable_eight_one=playable)
    return dict(receipt=proof, results=result)


def archive_support(engine):
    movie = E278 / "candidates" / f"{ARCHIVED_CASE}.fm2"
    trace = E278 / "trace.csv"
    receipt = trim.floor.load(E278 / "run.json")
    trace_sha = trim.floor.digest(trace)
    assert receipt["status"] == "complete" and receipt["outputs_sha256"]["trace.csv"] == trace_sha
    assert trace_sha == "7572b6056020a3cb9d3b203eec1d0faa69833f7f7dd11469db487853484cf894"
    assert receipt["candidate_sha256"][movie.name] == trim.floor.digest(movie)
    rows = stairs.trace(trace, 7653, 7658, ARCHIVED_CASE)
    base = stairs.pose(rows[7658])
    assert (base.x, base.y, base.motion[:5], base.state) == (15061, 128, (-24, 220, 24, 3, 2), 0)
    outcomes, selections = {}, {}
    for n in range(6):
        pose = stairs.pose(rows[7653])
        coasts = {}
        for f in range(7654, 7659):
            raw = rows[f][0x6FC]
            assert raw == 2
            if f > 7658 - n:
                raw &= ~2
                coasts[f] = raw
            pose = engine.step(pose, raw)
            original = stairs.pose(rows[f])
            expected = original._replace(motion=(original.motion[0], pose.motion[1], *original.motion[2:]))
            assert pose == expected
            if not n:
                assert pose == original
        valid = []
        for mode, hold in product(("both", "right"), range(1, 6)):
            prep = {7660: BOTH if mode == "both" else RIGHT}
            support = engine.first(pose, 7658, 7661, hold, prep)
            if support is None:
                continue
            for wait, second_hold in product(range(1, 9), range(1, 4)):
                entry, after, path = engine.second(support, wait, second_hold, LAST)
                if entry is None:
                    continue
                bridge = pose
                for f in range(7659, DEADLINE + 1):
                    bridge = engine.step(bridge, path[f])
                stats = dict(coasts=n, landing_force=pose.motion[1], prep=mode, middle=support[0],
                             first_hold=hold, second_hold=second_hold, wait=wait, entry=entry,
                             mouth_x=after.x/16, bridge_x=bridge.x/16)
                valid.append((entry, bridge.x, mode, hold, wait, second_hold, stats, coasts | path))
        if valid:
            best = min(valid)
            outcomes[n], selections[n] = best[-2:]
    return movie, rows, outcomes, selections


def verify_archive_support(movie, before, outcomes, selections):
    control = outcomes[0]
    best = min((k for k in outcomes if k), key=lambda k: (outcomes[k]["entry"], outcomes[k]["bridge_x"], k))
    pins = {}
    for n in (0, best):
        _, lines, indices, _ = stairs.h.read_movie(movie)
        original = stairs.movie_pads(movie)
        case = stairs.edited_trial(f"coast-{n}", selections[n], original)
        candidate = OUT / f"e278-coast-{n}.fm2"
        candidate.write_bytes(stairs.h.edited_movie(lines, indices, case))
        for suffix in ("", "-retry"):
            folder = OUT / f"pin-e278-coast-{n}{suffix}"
            report = folder / "validation.json"
            if report.is_file() and trim.floor.load(report)["status"] != "complete":
                continue
            try:
                observed, sha = restart.pinned_replay(candidate, folder, 7653, 7940)
                break
            except subprocess.CalledProcessError:
                continue
        else:
            raise RuntimeError(f"E278 phase {n} did not complete from power-on")
        assert observed[7653] == before[7653]
        assert stairs.pose(observed[7658]).motion[1] == outcomes[n]["landing_force"]
        actual_entry = outcomes[n]["entry"]
        for f in range(7654, actual_entry + 1):
            guess = stairs.wall.step(stairs.pose(observed[f - 1]), observed[f][0x6FC])
            assert guess == stairs.pose(observed[f]), (n, f)
        assert trim.world_eight(observed[actual_entry]) and observed[actual_entry][0x0E] == 3
        assert stairs.pose(observed[DEADLINE]).x / 16 == outcomes[n]["bridge_x"]
        ready = next(f for f, ram in observed.items() if trim.world_eight(ram) and ram[0x0E] == 8)
        pins[n] = dict(trace_sha256=sha, movie_sha256=trim.floor.digest(candidate), playable_eight_one=ready,
                       exact_motion_updates=actual_entry-7653)
        if n == best and (outcomes[n]["bridge_x"] < control["bridge_x"] or
                          outcomes[n]["bridge_x"] < 816.6875):
            retained = HERE / "candidates" / "earlier-supported-return.fm2"
            retained.parent.mkdir(exist_ok=True)
            shutil.copyfile(candidate, retained)
            pins[n]["movie"] = retained.relative_to(HERE).as_posix()
    return pins


def run(physical):
    tile, digest = terrain()
    stock, early, checked = controls(tile, digest)
    engine = Movement(tile)
    selected, measured = ordinary_screen(engine, stock)
    ordinary_checks = engine.updates
    limits = conditional(engine, stock, early)
    conditional_checks = engine.updates - ordinary_checks
    starting = engine.updates
    movie, rows, outcomes, choices = archive_support(engine)
    earlier = dict(parent_sha256=trim.floor.digest(movie), checks=engine.updates-starting,
                   routes=outcomes, pins=verify_archive_support(movie, rows, outcomes, choices) if physical else None)
    return dict(controls=checked, late_first=measured, ordinary_checks=ordinary_checks,
                conditional_checks=conditional_checks, conditional=limits, earlier_support=earlier,
                native=native(selected, stock) if physical else None)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--native", action="store_true")
    OUT.mkdir(parents=True, exist_ok=True)
    print(json.dumps(run(parser.parse_args().native), indent=2))
