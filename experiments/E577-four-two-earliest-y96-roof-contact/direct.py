#!/usr/bin/env python3
"""Compare earlier stock NES World 4-2 jumps from two measured Y96 supports."""

import argparse
from collections import Counter
import importlib.util
from itertools import product
import json
from pathlib import Path
import shutil


HERE = Path(__file__).resolve().parent
EXP = HERE.parent
ROOT = HERE.parents[1]
LOCAL = ROOT / "local/experiments"
OUT = LOCAL / "E577"
BRANCH, LOCK = 7520, 7596
FIRST_POSSIBLE_ROOF, FIRST_FOOT_X = 7546, 756*16
CAP_ROOF_X, CAP, A = 12113, 40, 128
STAIR_LIMIT = {48: 12181, 64: 11993}
E400 = LOCAL / "E400"
E311 = EXP / "E311-four-two-native-remake-start"
E568 = LOCAL / "E568/stair"

spec = importlib.util.spec_from_file_location(
    "early_roof_replay", EXP / "E534-four-two-earlier-e278-lip-brake/brake.py"
)
earlier = importlib.util.module_from_spec(spec)
spec.loader.exec_module(earlier)
carry, stairs = earlier.carry, earlier.stairs
falls = earlier.turn.envelope.falls
earlier.OUT = carry.OUT = OUT
PROFILES = {falls.signature(value): value for value in (0, 248)}


def is_main(pose):
    return pose.state == 0 and pose.y == 32 and pose.x >= FIRST_FOOT_X


def cap_x(frame):
    return CAP_ROOF_X + CAP*(frame-FIRST_POSSIBLE_ROOF)


def foot_summary(frame, pose):
    return dict(frame=frame, x=pose.x/16, y=pose.y, motion=pose.motion, carry=pose.fraction,
                y_force=pose.force, fall_force=pose.fall, sides=pose.sides)


def base_movies():
    transfer = E311 / "candidates/remake-from-r000.fm2"
    rows, sha = carry.pin_samples(transfer, LOCAL / "E311/fceux-transfer-001")
    assert sha == carry.load(E311 / "evidence.json")["transferred_trace_sha256"]
    assert rows[7161][0x0e] == 3 and rows[7161][0x6ff] == 0
    assert all(rows[f][0x750:0x752] == bytes((47, 0)) for f in range(7161, 7237))
    assert carry.live(rows[7236]) and not carry.live(rows[7235])
    assert (carry.x16(rows[7236]), rows[7236][0xce], rows[7236][0x1d]) == (384, 176, 0)
    bases = {}
    for trial, folder in zip(carry.load(E400 / "first.json")["trials"][:2],
                             ("fceux-hold32-7484-001", "fceux-hold32-7485-001-retry-1"), strict=True):
        name = trial["case"]
        movie = E400 / "floor-001/candidates" / f"{name}.fm2"
        tape, digest = carry.pin_samples(movie, E400 / folder)
        assert (carry.digest(movie), digest) == (trial["movie_sha256"], trial["pinned_trace_sha256"])
        data, original = (carry.fm2.read_movie(p)[3] for p in (movie, transfer))
        assert data[:7473] == original[:7473] and tape[7473] == rows[7473]
        assert all(a[::2] == b[::2] for a,b in zip(data, original, strict=True))
        root = stairs.pose(tape[BRANCH])
        assert (root.x, root.y, root.state, root.motion[:4], root.sides, root.fall) == (
            cap_x(BRANCH), 96, 0, (40, 100, 40, 1), 3, 144)
        assert root.fraction == trial["first_support"]["y_fraction"] and not tape[BRANCH][0x0d] & A
        assert stairs.wall.solid(704, 128) and not stairs.wall.solid(703, 128)
        bases[name] = (movie, tape, digest)
    return bases, sha


def support_key(frame, pose):
    phase = PROFILES.get(falls.signature(pose.fraction))
    return frame, pose.x, phase, pose.motion


def archived_roofs():
    archive = carry.load(E568 / "run.json")
    trace = E568 / "trace.csv"
    assert archive["status"] == "complete" and archive["outputs_sha256"][trace.name] == carry.digest(trace)
    roots = {}
    for name, frame, ram in carry.observed(E568):
        if name in roots or not carry.live(ram):
            continue
        pose = stairs.pose(ram)
        if is_main(pose):
            roots[name] = support_key(frame, pose)
    return set(roots.values()), archive["outputs_sha256"][trace.name]


def routine_foot(frame, pose):
    speed, force, cache, facing, moving, _, timer = pose.motion
    return (FIRST_POSSIBLE_ROOF <= frame <= 7569 and FIRST_FOOT_X <= pose.x <= cap_x(frame)
            and 0 < speed <= CAP and cache == speed and facing in (1,2) and moving == 1
            and force % 4 == 0 and timer == 0 and pose.vy == pose.force == 0 and pose.fall == 144
            and pose.sides == 3 and falls.signature(pose.fraction) in PROFILES)


def compare(bases, existing):
    runs, firsts, roofs, strong, tested = {}, {}, {}, {}, 0
    for name, (_, rows, _) in bases.items():
        firsts[name], roofs[name] = Counter(), Counter()
        for start, length in product(range(7521, 7524), range(4,33)):
            label = f"{name}-{start}-a{length}"
            recipe = carry.route(BRANCH, LOCK, ((start, length),))
            state = stairs.pose(rows[BRANCH])
            trajectory = {BRANCH:state}
            first, main, impacts = None, None, []
            for f in range(BRANCH+1, LOCK+1):
                previous = state
                pad = 65 | (A if start <= f < start+length else 0)
                state = stairs.wall.step(state, pad)
                trajectory[f] = state
                tested += 1
                if f == start:
                    assert previous.state == 0 and previous.y == 96 and state.state == 1
                if f > start and first is None and state.state == 0:
                    first = (f, state)
                if is_main(state) and main is None:
                    main = (f, state)
                if previous.vy < 0 and state.vy == 1:
                    # Ordinary gravity adds at most one raw vertical unit.
                    impacts.append((f, "head", state.x/16, state.y))
                if state.sides != 3:
                    impacts.append((f, "side", state.x/16, state.y))
            assert first is not None
            firsts[name][str(first[1].y)] += 1
            key = support_key(*main) if main else None
            if main:
                roofs[name][str(main[0])] += 1
            # A route that touches the wall or a roof tile after clearing its
            # accessible west lip can evade the ordinary support comparison.
            outside = (main is not None and not routine_foot(*main))
            inner_contact = any(x >= 766 and y >= 48 for _, _, x, y in impacts)
            head_contact = any(impact == "head" for _, impact, _, _ in impacts)
            beyond_cap = any(p.x > cap_x(f) for f, p in trajectory.items())
            outside_stair = any(p.state == 0 and p.y in STAIR_LIMIT and p.x > STAIR_LIMIT[p.y]
                                for p in trajectory.values())
            new = outside or head_contact or inner_contact or beyond_cap or outside_stair
            entry = dict(root=name, jump=start, hold=length, first=foot_summary(*first),
                         roof=foot_summary(*main) if main else None, dry_profile=key[2] if key else None,
                         lock=foot_summary(LOCK, state), impacts=impacts,
                         same_roof_key_in_e568=key in existing, outside=outside,
                         inner_contact=inner_contact, beyond_cap=beyond_cap, outside_stair=outside_stair)
            runs[label] = (recipe, trajectory, entry)
            if new:
                strong[label] = entry
    assert len(runs) == 174 and tested <= 14_000
    trajectories = {}
    for _, trace, summary in runs.values():
        key = summary["jump"], summary["hold"]
        after_launch = tuple(trace[f] for f in range(summary["jump"], LOCK+1))
        assert trajectories.setdefault(key, after_launch) == after_launch
    assert len(trajectories) == 87
    summaries = [row for _, _, row in runs.values()]
    roof_profiles = Counter(str(r["dry_profile"]) for r in summaries if r["roof"])
    farthest_stair = {y: max(p.x for _, trace, _ in runs.values() for p in trace.values()
                            if p.state == 0 and p.y == y)/16 for y in STAIR_LIMIT}
    return runs, strong, dict(schedules=len(runs), moves=tested, paired_after_takeoff=len(trajectories),
                              first_heights=firsts, roof_dates=roofs, roof_profiles=roof_profiles,
                              head_hits=sum(event[1] == "head" for row in summaries for event in row["impacts"]),
                              farthest_stair=farthest_stair)


def tests(bases, runs, leaders, play):
    receipts, candidate = {}, None
    for name, (parent, base, _) in bases.items():
        labels = [label for label, (_, _, row) in runs.items() if row["root"] == name]
        direct = [label for label in labels if runs[label][2]["roof"] and runs[label][2]["first"]["y"] == 32]
        earliest = min(direct, key=lambda label: (runs[label][2]["roof"]["frame"], -runs[label][2]["roof"]["x"], label))
        needs = [label for label in labels if label in leaders]
        control = (max(direct, key=lambda label: runs[label][2]["roof"]["frame"]) if name == min(bases)
                   else f"{name}-7521-a32")
        selected = list(dict.fromkeys((*needs, earliest, control)))[:2]
        plans = [(label, runs[label][0]) for label in selected]
        job = carry.job_for(parent, BRANCH, LOCK, plans, ((BRANCH, LOCK),))
        assert job["limits"]["max_emulated_frames"] <= 8_250
        native, report = carry.batch(name, parent, job, play)
        assert all(base[f] == ram for f, ram in native.pop("baseline").items() if f in base)
        checked = {}
        for label, rows in native.items():
            recipe, modeled, summary = runs[label]
            assert all(carry.live(ram) and stairs.pose(ram) == modeled[f] for f, ram in rows.items()), label
            assert all(rows[f][0x6fc] == (65 | (A if summary["jump"] <= f < summary["jump"]+summary["hold"] else 0))
                       for f in range(BRANCH+1, LOCK+1))
            movie = OUT / name / "candidates" / f"{label}.fm2"
            assert carry.digest(movie) == report["candidates"][movie.name]
            original, changed = (carry.fm2.read_movie(path)[3] for path in (parent, movie))
            assert original[:BRANCH] == changed[:BRANCH] and original[LOCK:] == changed[LOCK:]
            assert all(a[::2] == b[::2] for a,b in zip(original, changed, strict=True))
            assert tuple(row[1] for row in changed[BRANCH:LOCK]) == tuple(map(carry.fm2.button_mask, recipe))
            warp = rows[LOCK][0x6d6], carry.camera(rows[LOCK])
            checked[label] = dict(summary, lock_observed=warp, ram_samples=len(rows), movie_sha256=carry.digest(movie))
            if label in leaders and candidate is None:
                horizon = summary["roof"]["frame"] if summary["roof"] else LOCK
                pinned, digest = earlier.original_start(movie, "distinct-contact", BRANCH, horizon, play)
                assert pinned == {f: rows[f] for f in pinned}
                retained = HERE / "candidates/earlier-y96-contact.fm2"
                if play and not retained.exists():
                    retained.parent.mkdir(exist_ok=True)
                    shutil.copyfile(movie, retained)
                assert carry.digest(retained) == carry.digest(movie)
                candidate = dict(case=label, movie=retained.name, sha256=carry.digest(movie), trace_sha256=digest,
                                 matched_samples=len(pinned))
        receipts[name] = dict(trace_sha256=report["trace_sha256"], advances=report["advances"], checks=checked)
    return receipts, candidate


def run(play):
    terrain = stairs.setup_terrain()
    bases, transfer = base_movies()
    archived, archive_sha = archived_roofs()
    runs, leaders, report = compare(bases, archived)
    receipts, pin = tests(bases, runs, leaders, play)
    assert sum(row["advances"] for row in receipts.values()) <= 16_500
    return dict(controls=dict(terrain_sha256=terrain, e311_trace_sha256=transfer, e568_trace_sha256=archive_sha,
                              firsts={name: dict(movie_sha256=carry.digest(movie), trace_sha256=sha,
                                                 support=foot_summary(BRANCH, stairs.pose(tape[BRANCH])))
                                      for name, (movie, tape, sha) in bases.items()}),
                screen=report, new={label: row for label,row in leaders.items()}, native=receipts, pin=pin)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--play", action="store_true")
    print(json.dumps(run(parser.parse_args().play), indent=2))
