#!/usr/bin/env python3
"""Check dated turns from real stock NES 4-2 roof relands."""

import argparse
from collections import Counter, defaultdict
import csv
import importlib.util
import json
from pathlib import Path
import shutil
from typing import NamedTuple


HERE = Path(__file__).resolve().parent
EXP = HERE.parent
ROOT = HERE.parents[1]
LOCAL = ROOT / "local/experiments"
OUT = LOCAL / "E580"
SCOUT = LOCAL / "E253/scout-001"
E253 = EXP / "E253-four-two-earlier-roof-reland"
E579 = EXP / "E579-four-two-earlier-west-offset-turn"
FIRST, LAST, GATE = 7627, 7633, 7710
TARGET = {7656: 15178, 7657: 15104, 7658: 15060, 7659: 15003,
          7660: 14968, 7661: 14928, 7662: 14888}

spec = importlib.util.spec_from_file_location(
    "intermediate_reland_control", EXP / "E534-four-two-earlier-e278-lip-brake/brake.py"
)
earlier = importlib.util.module_from_spec(spec)
spec.loader.exec_module(earlier)
carry, stairs, roof, corner = earlier.carry, earlier.stairs, earlier.roof, earlier.corner
earlier.OUT = carry.OUT = OUT
falls = earlier.turn.envelope.falls
SIGNATURES = {falls.signature(p): p for p in (0, 248)}
GROUND = tuple(earlier.turn.GROUND.items())


class Witness(NamedTuple):
    origin: str
    frame: int
    inputs: bytes


def control(movie, archive):
    rows, digest = carry.pin_samples(movie, archive)
    sky = min(f for f in rows if f >= 7614 and carry.live(rows[f]))
    first = next(f for f in range(sky, max(rows)+1)
                 if rows[f][0x1d] == 0 and rows[f][0xce] == 128)
    terrain = roof.terrain(rows[sky])
    for f in range(sky+1, first+1):
        state = rows[f]
        assert carry.live(state) and carry.camera(state) == 770 and state[0x6d6] == 6
        assert roof.terrain(state) == terrain
        assert stairs.wall.step(stairs.pose(rows[f-1]), state[0x6fc]) == stairs.pose(state), f
    return rows, terrain, dict(movie_sha256=carry.digest(movie), trace_sha256=digest,
                               support=carry.pose(first, rows[first]), compared_moves=first-sky)


def authenticate():
    terrain_sha = stairs.setup_terrain()
    slow_movie = E253 / "candidates/slow-support.fm2"
    fast_movie = E579 / "candidates/earlier-offset-support.fm2"
    slow, tiles, slow_report = control(slow_movie, LOCAL / "E253/fceux-slow-support-001")
    fast, other, fast_report = control(fast_movie, LOCAL / "E579/fceux-earlier-offset-support-minimal")
    assert tiles == other
    assert (carry.x16(slow[7662]), slow[7662][0x57], fast[7660][0x57], carry.x16(fast[7660])) == (
        15002, 232, 232, 14969)
    assert (fast[7632][0x57], carry.x16(fast[7632])) == (9, 15318)

    parent = EXP / "E123-warp-room-ground-start/candidates/earlier-high-floor.fm2"
    pinned, pin_hash = carry.pin_samples(parent, LOCAL / "E123/fceux-earlier-high-floor-001")
    reference, reference_hash = carry.pin_samples(earlier.SOURCE, LOCAL / "E122/fceux-retimed-roof-001")
    assert reference[7161][0x0e] == 3 and reference[7161][0x6ff] == 0
    assert all(reference[f][0x750:0x752] == bytes((47, 0)) for f in range(7161, 7237))
    assert carry.live(reference[7236]) and not carry.live(reference[7235])
    assert (carry.x16(reference[7236]), reference[7236][0xce], reference[7236][0x1d]) == (384, 176, 0)
    parent_inputs = carry.fm2.read_movie(parent)[3]
    assert parent_inputs[:7236] == carry.fm2.read_movie(earlier.SOURCE)[3][:7236]
    assert pinned[7268] == reference[7268]
    assert all(carry.fm2.read_movie(m)[3][:7161] == parent_inputs[:7161] for m in (slow_movie, fast_movie))
    receipt = carry.load(SCOUT / "run.json")
    path = SCOUT / "milestones.csv"
    milestone_sha = carry.digest(path)
    assert receipt["status"] == "complete" and receipt["counters"]["control_replays"] == 1
    assert receipt["hashes_sha256"]["movie"] == carry.digest(parent)
    assert receipt["outputs_sha256"][path.name] == milestone_sha
    roots, anchors, seen, phases = {}, {}, Counter(), defaultdict(Counter)
    with path.open(newline="") as handle:
        for row in csv.DictReader(handle):
            case, frame = row["episode_id"], int(row["frame"])
            if case == "baseline" or row["milestone_id"] != "lip" or not FIRST <= frame <= 7630:
                continue
            raw = bytes.fromhex(row["ram_hex"])
            x, motion, land, y, speed, force, fraction, bits = corner.pose(raw)
            assert carry.live(raw) and carry.camera(raw) == 770 and raw[0x6d6] == 6
            assert raw[0x750:0x752] == bytes((47, 0)) and roof.terrain(raw) == tiles
            assert 954*16 <= x < roof.EDGE and land == 0 and y == 32 and speed == force == 0
            assert raw[0x70a] == 144 and bits == 255 and 0 < motion[0] <= 40 and motion[4] == 1
            phase = SIGNATURES[falls.signature(fraction)]
            movie = SCOUT / "candidates" / f"{case}.fm2"
            assert receipt["candidate_sha256"][movie.name] == carry.digest(movie)
            inputs = carry.fm2.read_movie(movie)[3]
            assert inputs[:7541] == parent_inputs[:7541]
            assert all(a[::2] == b[::2] for a,b in zip(inputs, parent_inputs, strict=True))
            key = frame, x, motion, fraction
            anchors[case, frame] = movie, raw
            roots.setdefault(key, Witness(case, frame, b""))
            seen[frame] += 1
            phases[frame][phase] += 1
    assert sum(seen.values()) == 123
    return roots, anchors, tiles, dict(terrain_sha256=terrain_sha, e253=slow_report, e579=fast_report,
                              archived_parent_movie_sha256=carry.digest(parent), archived_parent_trace=pin_hash,
                              e122_earliest_room_trace=reference_hash,
                              milestones_sha256=milestone_sha, rows=dict(seen), profiles=dict(phases),
                              distinct_origins=len(roots))


def foot_dates(tiles):
    assert {falls.signature(p) for p in range(256)} == set(SIGNATURES)
    ages = {}
    for signature, phase in SIGNATURES.items():
        ages[phase] = [age for age, (foot, side, shallow, high, live) in enumerate(signature, 1)
                       if (foot, side, shallow, high, live) == (10, 9, True, False, True)]
    assert ages == {0: [29], 248: [28, 29]}
    # A second fast-profile shallow sample with raw -24 has no side
    # obstruction. Its previous X was 24 units farther east and already
    # over the pipe at the first shallow sample, so it already landed.
    for x in range(916*16, max(TARGET[date] for date in range(7657,7663))+1):
        assert all(not tiles[((x//16+dx)//16, 9)] for dx in (2, 13))
        assert any(tiles[(((x+24)//16+dx)//16, 10)] for dx in (3, 12))
    return ages


def releases(roots, after, earliest):
    active, by_date = {}, defaultdict(dict)
    widths, moves = {}, 0
    capped = None
    for f in range(after+1, LAST+1):
        for (frame, x, motion, fraction), witness in roots.items():
            if frame == f-1:
                active.setdefault((x, motion, fraction), witness)
        settled = {}
        for (x, motion, fraction), history in active.items():
            for effect, pad in GROUND:
                advanced = roof.advance(motion, effect)
                provisional = x + advanced[0]
                moves += 1
                updated = history._replace(inputs=history.inputs+bytes((pad,)))
                if provisional < roof.EDGE:
                    settled.setdefault((provisional, advanced, fraction), updated)
                    continue
                assert advanced[0] > 0
                if f >= earliest:
                    phase = SIGNATURES[falls.signature(fraction)]
                    fell = (provisional, advanced, 2, 32, 0, 0, fraction, 255)
                    by_date[f, phase].setdefault(fell, updated)
        active = settled
        widths[f] = len(active)
        if moves > 2_000_000 or len(active) > 150_000:
            capped = f
            break
    return by_date, dict(moves=moves, grounded_widths=widths, capped=capped)


def first_pipe(starts, tiles, release, phase):
    date = release + (28 if phase == 248 else 29)
    target = TARGET[date]
    relaxed = {s: s[0] + earlier.prior.favorable(s[1][0], date-release, True) for s in starts}
    active = {s: w for s, w in starts.items() if relaxed[s] <= target}
    report = dict(starts=len(starts), after_initial_prune=len(active), lowest_release_speed=min(
        (s[1][0] for s in starts), default=None), lowest_granted_x=min(relaxed.values(), default=None))
    if report["lowest_granted_x"] is not None:
        report["lowest_granted_x"] /= 16
    widths, moves, capped = {}, 0, None
    for f in range(release+1, date+1):
        if not active:
            break
        following = {}
        for before, history in active.items():
            for pad in range(4):
                moves += 1
                provisional = before[0] + corner.lateral(before[1], pad, before[-1])[0]
                if provisional >= earlier.WALL:
                    continue
                after = corner.step(before, pad, tiles, 144)
                if after is None:
                    continue
                x, motion, state, y = after[:4]
                if f == date:
                    if state != 0 or y != 128 or motion[0] != -24 or not 916*16 <= x <= target:
                        continue
                elif not state or x + earlier.prior.favorable(motion[0], date-f, x >= roof.EDGE) > target:
                    continue
                following.setdefault(after, history._replace(inputs=history.inputs+bytes((64 | pad,))))
        active = following
        widths[f] = len(active)
        if moves > 3_000_000 or len(active) > 150_000:
            capped = f
            break
    winner = min(active, key=lambda state: (state[0], state[1], active[state])) if active and capped is None else None
    report.update(support_date=date, target=target/16, moves=moves, widths=widths, capped=capped,
                  supports=len(active) if capped is None else None, best_support=winner[0]/16 if winner else None)
    return report, (winner, active[winner]) if winner else None


def forecast_x(x, frame):
    return x-sum(min(40, 24+2*age) for age in range(1, GATE-frame+1))


def verify(anchors, winner, play):
    projected, release, end, expected, history = winner
    origin, branch, inputs = history
    parent, raw = anchors[origin, branch]
    schedule = tuple(map(earlier.mask, inputs))
    job = carry.job_for(parent, branch, end, (("reland-turn", schedule),), ((branch, end),))
    assert job["limits"]["max_emulated_frames"] <= 8_200
    sample, receipt = carry.batch("reland-turn", parent, job, play)
    changed = sample["reland-turn"]
    assert sample["baseline"][branch] == raw == changed[branch]
    assert not changed[release-1][0x1d] and all(changed[f][0x1d] for f in range(release, end))
    assert corner.pose(changed[end]) == expected
    for f in range(branch+1, end+1):
        state = changed[f]
        assert carry.live(state) and state[0x6d6] == 6 and carry.camera(state) == 770
        assert stairs.wall.step(stairs.pose(changed[f-1]), state[0x6fc]) == stairs.pose(state), f
    tape = OUT / "reland-turn/candidates/reland-turn.fm2"
    assert receipt["candidates"][tape.name] == carry.digest(tape)
    original, edited = (carry.fm2.read_movie(p)[3] for p in (parent, tape))
    assert edited[:branch] == original[:branch] and edited[end:] == original[end:]
    assert all(a[::2] == b[::2] for a,b in zip(original, edited, strict=True))
    pinned, sha = earlier.original_start(tape, "reland-turn", branch, end, play)
    assert pinned == changed
    retained = HERE / "candidates/intermediate-reland-support.fm2"
    if play and not retained.exists():
        retained.parent.mkdir(exist_ok=True)
        shutil.copyfile(tape, retained)
    assert carry.digest(retained) == carry.digest(tape)
    return dict(movie=retained.name, sha256=carry.digest(tape), trace_sha256=sha,
                native_advances=receipt["advances"], matched_ram_samples=len(pinned),
                origin=origin, starting=carry.pose(branch, pinned[branch]),
                release=carry.pose(release, pinned[release]), support=carry.pose(end, pinned[end]),
                favorable_x_7710=projected/16)


def compare(starts, tiles, earliest):
    reports, leaders = {}, []
    for release in range(earliest, LAST+1):
        for phase in (248, 0):
            report, winner = first_pipe(starts[release, phase], tiles, release, phase)
            reports[f"{release}-{phase}"] = report
            if winner:
                expected, inputs = winner
                f = report["support_date"]
                leaders.append((forecast_x(expected[0], f), release, f, expected, inputs))
    return reports, leaders


def neighbors(tiles, anchors):
    def module(experiment, script):
        spec = importlib.util.spec_from_file_location(script, experiment / f"{script}.py")
        imported = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(imported)
        return imported
    e543 = EXP / "E543-four-two-airborne-reland-brake"
    e548 = EXP / "E548-four-two-7626-reland-brake"
    early = module(e543, "reland")
    late = module(e548, "edge")
    roots, reports = {}, {}
    for label, case, incoming, directory, previous_key in (
        ("E543", early, early, e543, "incoming"),
        ("E548", late, late.base, e548, "air_to_relands"),
    ):
        stock, loaded, proof = case.authenticate()
        assert loaded == tiles
        exact, report = incoming.incoming_relands(stock)
        assert json.loads(json.dumps(report)) == carry.load(directory / "evidence.json")[previous_key]
        anchors[label, case.START] = case.MOVIE, stock[case.START]
        for pose, path in exact.items():
            assert pose.state == 0 and pose.sides == 3 and pose.fall == 144 and pose.vy == pose.force == 0
            assert pose.x < roof.EDGE and pose.motion[0] > 0
            key = case.RELAND, pose.x, pose.motion, pose.fraction
            roots.setdefault(key, Witness(label, case.START, path))
        reports[label] = dict(proof=proof, incoming=report,
                              min_reland_speed=min(p.motion[0] for p in exact),
                              max_reland_speed=max(p.motion[0] for p in exact))
    return roots, reports


def run(play):
    roots, anchors, tiles, controls = authenticate()
    controls["pipe_shallow_ages"] = foot_dates(tiles)
    starts, ground = releases(roots, FIRST, FIRST+1)
    reports, leaders = compare(starts, tiles, FIRST+1)
    incoming, proof = neighbors(tiles, anchors)
    starts, later_ground = releases(incoming, 7625, 7629)
    later, further = compare(starts, tiles, 7629)
    leaders.extend(further)
    pin = verify(anchors, min(leaders), play) if leaders else None
    return dict(controls=controls, ground=ground, cohorts=reports,
                earlier_relands=dict(controls=proof, ground=later_ground, cohorts=later), verified=pin)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--play", action="store_true")
    print(json.dumps(run(parser.parse_args().play), indent=2))
