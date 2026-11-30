#!/usr/bin/env python3
"""Test the sixteenth-pixel split at the stock 4-2 roof departure."""

import argparse
import importlib.util
import json
from pathlib import Path
import shutil

HERE = Path(__file__).resolve().parent
EXP = HERE.parent
ROOT = HERE.parents[1]
LOCAL = ROOT / "local/experiments"
OUT = LOCAL / "E569"
E564 = EXP / "E564-four-two-early-low-pipe-launch"
E556 = EXP / "E556-four-two-zero-fall-return-phases"
ARCHIVE = LOCAL / "E564/ground-retune"
START, WAIT, END, RETURN_END = 7627, 7631, 7660, 7713
DATES = {7631: (7659, 15004), 7632: (7660, 14980)}

spec = importlib.util.spec_from_file_location("early_ground", EXP / "E534-four-two-earlier-e278-lip-brake/brake.py")
earlier = importlib.util.module_from_spec(spec)
spec.loader.exec_module(earlier)
earlier.OUT, earlier.START = OUT, START
carry, roof, corner, stairs, turn = earlier.carry, earlier.roof, earlier.corner, earlier.stairs, earlier.turn
carry.OUT = OUT


def controls(play):
    receipt = carry.load(ARCHIVE / "run.json")
    assert receipt["status"] == "complete" and receipt["counters"]["control_replays"] == 1
    archive_sha = carry.digest(ARCHIVE / "trace.csv")
    assert receipt["outputs_sha256"]["trace.csv"] == archive_sha
    paired = carry.load(E564 / "evidence.json")["ground"]["matched_sixteenth"]
    by_label = {label: name for label, name in zip(("cap", "west"), paired, strict=True)}
    archived = {name: {} for name in paired}
    for episode, frame, raw in carry.observed(ARCHIVE):
        if START <= frame <= END and episode in archived:
            archived[episode][frame] = raw
    movies = {label: ARCHIVE / "candidates" / f"{name}.fm2"
              for label, name in by_label.items()}
    for label, movie in movies.items():
        assert receipt["candidate_sha256"][movie.name] == carry.digest(movie)
        assert carry.fm2.read_movie(movie)[3][:7161] == carry.fm2.read_movie(earlier.SOURCE)[3][:7161]
    cap, cap_sha = carry.pin_samples(E564 / "candidates/early-low-pipe.fm2", LOCAL / "E564/fceux-early-low-pipe-offscreen")
    assert carry.digest(movies["cap"]) == carry.digest(E564 / "candidates/early-low-pipe.fm2")
    west, west_sha = earlier.original_start(movies["west"], "west-control", START, END, play)
    assert {f: cap[f] for f in range(START, END+1)} == archived[by_label["cap"]]
    assert west == archived[by_label["west"]]
    tile, terrain_sha = earlier.return_path.terrain()
    tiles = roof.terrain(west[START])
    for trace in (cap, west):
        for f in range(START+1, END+1):
            assert earlier.return_path.trim.world_eight(trace[f]) is False
            assert carry.live(trace[f]) and carry.camera(trace[f]) == 770 and trace[f][0x6d6] == 6
            assert roof.terrain(trace[f]) == tiles
            assert stairs.wall.step(stairs.pose(trace[f-1]), trace[f][0x6fc]) == stairs.pose(trace[f])
    for f in range(START, WAIT):
        expected, shifted = stairs.pose(cap[f]), stairs.pose(west[f])
        assert expected.x-shifted.x == 1 and expected._replace(x=shifted.x) == shifted
    a, b = stairs.pose(cap[WAIT]), stairs.pose(west[WAIT])
    assert (a.x, a.state, b.x, b.state, b.motion[:4]) == (15312, 2, 15311, 0, (11, 176, 11, 3))
    assert (west[7632][0x6fc], west[7632][0x33], west[END][0x57]) == (2, 2, 240)
    zero_movie = E556 / "candidates/zero-fall-return.fm2"
    zero_folder = next(d for d in (LOCAL / "E556/fceux-return-force-0", LOCAL / "E556/fceux-return-force-0-retry")
                       if (d / "complete.txt").exists())
    late, late_sha = carry.pin_samples(zero_movie, zero_folder)
    assert (carry.x16(late[7660]), late[7660][0x57], late[7712][0x0e]) == (14980, 232, 3)
    return movies, dict(cap=cap, west=west), tile, tiles, {
        7659: (E564 / "candidates/early-low-pipe.fm2", cap),
        7660: (zero_movie, late),
    }, dict(native_trace_sha256=archive_sha, terrain_sha256=terrain_sha,
            cap_trace_sha256=cap_sha, west_trace_sha256=west_sha, late_trace_sha256=late_sha,
            cap=carry.pose(WAIT, cap[WAIT]), west=carry.pose(WAIT, west[WAIT]),
            original_west_departure=carry.pose(7632, west[7632]),
            original_west_support=carry.pose(7660, west[7660]))


def exact(release, stock, terrain):
    at, target = DATES[release]
    x, horizontal, state, *vertical, sides = corner.pose(stock[START])
    assert (state, sides, vertical) == (0, 255, [32, 0, 0, 248])
    relation = earlier.speed_grant()
    reverse = earlier.reverse_ground(x, release, at, target, relation)
    active = {(x, horizontal): b""} if (reverse[START].get(horizontal[0], 0) >> x) & 1 else {}
    moves, width, capped = 0, {}, None
    for f in range(START+1, at+1):
        if f <= release:
            active, steps = earlier.grounded(active, f, release, reverse[f], stock, relation, vertical)
        else:
            active, steps = earlier.falling(active, f, at, target, stock, terrain)
        moves += steps
        width[f] = len(active)
        if moves > 2_000_000 or len(active) > 120_000:
            capped = f
            break
        if not active:
            break
    info = dict(moves=moves, width=width, capped=capped, reachable=len(active) if capped is None else None,
                support_positions=sorted({entry[0]/16 for entry in active}) if capped is None else None)
    return info, active if capped is None else {}


def repair(stock):
    current = stairs.pose(stock[WAIT])
    first = stairs.wall.step(current, 0)
    assert (first.x, first.state, first.motion[0], first.motion[3]) == (15321, 2, 10, 3)
    phase = first
    for f in range(7633, END+1):
        phase = stairs.wall.step(phase, stock[f][0x6fc])
    pads = bytes(stock[f][0x6fc] if f != 7632 else 0 for f in range(START+1, END+1))
    return dict(first=dict(x=first.x/16, y=first.y, motion=first.motion),
                landing=dict(x=phase.x/16, y=phase.y, motion=phase.motion, state=phase.state)), pads, phase


def last_ground_choices(stock):
    before = stairs.pose(stock[7630])

    def output(pad):
        next_pose = stairs.wall.step(before, pad)
        return next_pose.x/16, next_pose.motion[0], next_pose.motion[3], next_pose.state

    representative = {name: output(pad) for name, pad in (
        ("neutral", 0), ("left", 2), ("left+right", 3), ("right", 1)
    )}
    assert set(representative.values()) == {output(pad) for pad in (*range(16), *range(64, 80))}
    return representative


def fixed_route(init, tile, start, rows):
    current = init
    gate = None
    for f in range(start+1, 7713):
        current = stairs.wall.step(current, rows[f][0x6fc])
        if f == 7710:
            gate = current.x/16
        if rows[f][0x6fc] & 4 and earlier.return_path.mouth(current, tile):
            return dict(latch=f, x_on_7710=gate, x_at_latch=current.x/16)
    return None


def export_path(label, movie, pads, at, donor, play):
    _, body, indices, before = carry.fm2.read_movie(movie)
    edits = [dict(frame=f, length=1, buttons=earlier.mask(pad))
             for f, pad in zip(range(START+1, at+1), pads, strict=True)]
    if donor:
        source = carry.fm2.read_movie(donor)[3]
        text = stairs.movie_pads(donor)
        assert len(before) == len(source)
        assert all(a[::2] == b[::2] for a, b in zip(before, source, strict=True))
        edits.extend(dict(frame=f, length=1, buttons=text[f-1]) for f in range(at+1, len(before)+1)
                     if before[f-1][1] != source[f-1][1])
    materialized = carry.fm2.edited_movie(body, indices, dict(edits=edits))
    tape = OUT / f"{label}.fm2"
    if play and not tape.exists():
        tape.write_bytes(materialized)
    assert tape.read_bytes() == materialized
    after = carry.fm2.read_movie(tape)[3]
    assert before[:START] == after[:START] and all(a[::2] == b[::2] for a, b in zip(before, after, strict=True))
    if donor:
        assert after[at:] == source[at:]
    else:
        assert before[at:] == after[at:]
    return tape


def pin(label, movie, pads, at, init, stock, tile, donors, play, retain=False):
    donor, rows = donors[at]
    result = fixed_route(init, tile, at, rows)
    exported = export_path(label, movie, pads, at, donor if result else None, play)
    actual, digest = earlier.original_start(exported, label, START, 7940 if result else END, play)
    assert actual[START] == stock[START]
    assert stairs.pose(actual[at]) == init
    for f in range(START+1, at+1):
        assert carry.live(actual[f]) and carry.camera(actual[f]) == 770 and actual[f][0x6d6] == 6
        assert stairs.wall.step(stairs.pose(actual[f-1]), actual[f][0x6fc]) == stairs.pose(actual[f])
    if result:
        latch = result["latch"]
        assert (actual[latch-1][0x0e], actual[latch][0x0e]) == (8, 3)
        assert earlier.return_path.trim.world_eight(actual[latch])
        assert carry.x16(actual[7710])/16 == result["x_on_7710"]
        result["playable_8_1"] = next(f for f in range(latch+1, 7941)
                           if actual[f][0x0e] == 8 and earlier.return_path.trim.world_eight(actual[f]))
    saved = exported
    if retain:
        saved = HERE / "candidates" / f"{label}.fm2"
        if play and not saved.exists():
            saved.parent.mkdir(exist_ok=True)
            shutil.copyfile(exported, saved)
        assert carry.digest(saved) == carry.digest(exported)
    return dict(movie=saved.relative_to(ROOT).as_posix(), movie_sha256=carry.digest(saved),
                trace_sha256=digest, first_west_cap=next(f for f in range(START, at+1) if actual[f][0x57] == 232),
                release=next(carry.pose(f, actual[f]) for f in range(START+1, at+1) if actual[f][0x1d] == 2),
                support=carry.pose(at, actual[at]), return_check=result)


def run(play):
    movies, stock, tile, terrain, donors, proof = controls(play)
    tests, candidate = {}, []
    observed_repair, fixed, repaired = repair(stock["west"])
    for label, trace in stock.items():
        tests[label] = {}
        for date, (landing, cutoff) in DATES.items():
            summary, active = exact(date, trace, terrain)
            tests[label][date] = summary
            for state, path in active.items():
                if state[0] >= cutoff:
                    continue
                pads = bytes(pad if f <= date else (trace[f][0x6fc] & ~3) | pad
                            for f, pad in zip(range(START+1, landing+1), path, strict=True))
                pose = stairs.wall.Pose(state[0], state[3], state[1], state[2],
                                        *state[4:-1], 144, 144, False, state[-1] & 3)
                suffix = fixed_route(pose, tile, landing, donors[landing][1])
                candidate.append((suffix["latch"] if suffix else 9999,
                                  suffix["x_on_7710"] if suffix else 9999, state[0] + 40*(landing-7659),
                                  label, date, pads, pose))
    pinned = {}
    if repaired.state == 0 and repaired.y == 128 and repaired.motion[0] == -24:
        pinned["facing-repair"] = pin("facing-repair", movies["west"], fixed, 7660, repaired,
                                      stock["west"], tile, donors, play)
    if candidate:
        _, _, _, label, date, pads, pose = min(candidate)
        if date != 7632 or pose != repaired:
            pinned["best-support"] = pin(f"{label}-{date}-support", movies[label], pads, DATES[date][0],
                                         pose, stock[label], tile, donors, play, retain=True)
    return dict(controls=proof, match_on_7631={label:last_ground_choices(rows) for label, rows in stock.items()},
                matched_repair=observed_repair, exact=tests, pinned=pinned)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--play", action="store_true")
    print(json.dumps(run(parser.parse_args().play), indent=2))
