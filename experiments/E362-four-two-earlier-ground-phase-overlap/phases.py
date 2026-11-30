#!/usr/bin/env python3
"""Match early ground steering to 4-2 return gates with exact position bitsets."""

import argparse
from collections import Counter
import csv
import importlib.util
import json
from pathlib import Path
import sys
from time import monotonic

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = ROOT / "local/experiments/E362"
retained = ROOT / "experiments/E358-four-two-grounded-prelock-steering/grounded.py"
spec = importlib.util.spec_from_file_location("earlier_ground", retained)
grounded = importlib.util.module_from_spec(spec)
spec.loader.exec_module(grounded)
prelock, turn, roof, jump = grounded.prelock, grounded.turn, grounded.roof, grounded.jump
FIRST, X = 7560, 792 * 16 + 1
CAP, DATES = jump.CAP, grounded.DATES
MOVEMENT, WIDTH, SECONDS = 100_000_000, 600_000, 120


def roots():
    checked, evidence = turn.measured_roots()
    folder = turn.E132_LOCAL
    receipt = json.loads((folder / "run.json").read_text())
    toolchain = json.loads((ROOT / "toolchain.json").read_text())
    assert receipt["hashes_sha256"]["rom"] == toolchain["baseline"]["rom_file_sha256"]
    source = {}
    with (folder / "trace.csv").open(newline="") as stream:
        for row in csv.DictReader(stream):
            if int(row["frame"]) != FIRST or row["episode_id"] == "baseline":
                continue
            ram = bytes.fromhex(row["ram_hex"])
            pose = prelock.stairs.pose(ram)
            assert (pose.x, pose.y, pose.state, pose.fall, pose.fraction, pose.sides) == (X, 32, 0, 144, 248, 3)
            assert (pose.motion[0], pose.motion[2:]) == (40, (40, 1, 1, True, 0))
            assert (ram[0x6D6], ram[0x723], ram[0x71A] * 256 + ram[0x71C]) == (0, 0, 680)
            source.setdefault(pose.motion, row["episode_id"])
    assert {h[1] for h in source} == set(range(0, 256, 4))
    hashes = {}
    for trial in source.values():
        movie = folder / "candidates" / f"{trial}.fm2"
        hashes[trial] = roof.digest(movie)
        assert receipt["candidate_sha256"][movie.name] == hashes[trial]
    evidence.pop("selected_movie_hashes")
    evidence.update(earlier_states=len(source), earlier_movie_hashes=hashes,
                    rom_sha256=receipt["hashes_sha256"]["rom"], runtime_sha256=receipt["hashes_sha256"]["runner"])
    return source, set(checked), evidence


def pace(date):
    return X + (date - FIRST) * CAP


def masks(exact):
    pairs = {date: {(x, h[0]) for x, h in nodes} for date, nodes in exact.items()}
    backwards = turn.reverse(pairs, start=FIRST)
    possible, arrivals = {}, {}
    for date, pairs_on_date in backwards.items():
        required = {}
        for x, raw in pairs_on_date:
            loss = pace(date) - x
            if loss >= 0:
                required[raw] = required.get(raw, 0) | (1 << loss)
        possible[date] = required
    for date, nodes in exact.items():
        targets = {}
        for x, h in nodes:
            loss = pace(date) - x
            if loss >= 0:
                targets[h[:6]] = targets.get(h[:6], 0) | (1 << loss)
        arrivals[date] = targets
    assert possible[FIRST][CAP] & 1
    return possible, arrivals


def backtrack(layers, origins, date, after, loss):
    inputs = bytearray()
    while date > FIRST:
        loss -= CAP - after[0]
        assert loss >= 0
        bit = 1 << loss
        witness = None
        for motion, positions in layers[date - 1].items():
            if not positions & bit:
                continue
            witness = next(((motion, raw) for moved, raw in turn.ground_moves(motion) if moved == after), None)
            if witness is not None:
                break
        assert witness is not None, date
        after, raw = witness
        inputs.append(raw)
        date -= 1
    assert loss == 0
    return origins[after], list(reversed(inputs))


def search(origins, exclusions, targets):
    possible, arrivals = masks(targets)
    layers = {FIRST: {motion: 1 for motion in origins}}
    totals = Counter()
    matched = {}
    excluded = Counter()
    demographics = []
    problem = None
    end = monotonic() + SECONDS
    try:
        for date in range(FIRST + 1, max(DATES) + 1):
            old = layers[date - 1]
            following = {}
            valid, release = possible[date], arrivals.get(date, {})
            for motion, locations in old.items():
                for after, _ in turn.ground_moves(motion):
                    totals["phase_advances"] += 1
                    totals["advances"] += locations.bit_count()
                    if totals["advances"] > MOVEMENT:
                        raise prelock.direct.LimitReached("movement limit")
                    if totals["phase_advances"] % 4096 == 0 and monotonic() >= end:
                        raise prelock.direct.LimitReached("time limit")
                    moved = locations << (CAP - after[0])
                    continuation = moved & valid.get(after[0], 0)
                    if continuation:
                        following[after] = following.get(after, 0) | continuation
                    winning = moved & release.get(after[:6], 0)
                    while winning:
                        bit = winning & -winning
                        loss = bit.bit_length() - 1
                        key = date, after, loss
                        if key not in matched:
                            position = pace(date) - loss
                            matched[key] = targets[date][position, (*after[:6], 0)]
                            print(f"Qualifying release on {date} at X{position / 16}", file=sys.stderr, flush=True)
                        winning ^= bit
            if date in exclusions:
                for x, motion in exclusions[date]:
                    bit = 1 << (pace(date) - x)
                    if following.get(motion, 0) & bit:
                        excluded[date] += 1
                        left = following[motion] ^ bit
                        if left:
                            following[motion] = left
                        else:
                            del following[motion]
            width = sum(bits.bit_count() for bits in following.values())
            totals["peak"] = max(totals["peak"], width)
            totals["peak_phases"] = max(totals["peak_phases"], len(following))
            if width > WIDTH:
                raise prelock.direct.LimitReached("layer width limit")
            layers[date] = following
            demographics.append(dict(date=date, motion_phases=len(following), exact_states=width, advances=totals["advances"]))
            if date in (7584, 7596, 7612, 7620, *DATES):
                print(f"Frame {date}: {width:,} states, {totals['advances']:,} exact movement checks", file=sys.stderr, flush=True)
            if not following:
                break
    except prelock.direct.LimitReached as err:
        problem = dict(date=date, reason=str(err))
    paths = []
    for (date, after, loss), ((score, support_date, support), fall) in sorted(matched.items(), key=lambda item: item[1][0])[:8]:
        source, ground = backtrack(layers, origins, date, after, loss)
        paths.append(dict(source=source, release=date, release_motion=after, release_x=(pace(date) - loss) / 16,
                          ground=ground, fall=list(fall), support=support, support_date=support_date, projection=score / 16))
    return dict(totals=totals, excluded=excluded, layers=demographics, interrupted=problem, releases=len(matched), paths=paths)


def screen():
    parent, tiles, controls = prelock.controls()
    origins, fixed, evidence = roots()
    exact, falls = grounded.backward_falls(tiles)
    exclusions = {prelock.FIRST: {(parent.x, parent.motion)}, prelock.LOCK: fixed}
    comparison = search(origins, exclusions, exact)
    return dict(controls=controls, roots=evidence, falls=falls, comparison=comparison)


def report():
    path = OUT / "screen.json"
    full = json.loads(path.read_text())
    assert full["controls"] == prelock.controls()[-1]
    checked = full["comparison"]
    origins = {key: value for key, value in full["roots"].items() if key != "earlier_movie_hashes"}
    return dict(screen_sha256=roof.digest(path), controls=full["controls"], roots=origins, falls=full["falls"],
                comparison={key: value for key, value in checked.items() if key not in ("layers", "paths")},
                completed_updates=len(checked["layers"]),
                last_complete_frame=checked["layers"][-1]["date"] if checked["layers"] else FIRST)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("screen", "report"))
    stage = parser.parse_args().stage
    print(json.dumps(screen() if stage == "screen" else report(), indent=2))


if __name__ == "__main__":
    main()
