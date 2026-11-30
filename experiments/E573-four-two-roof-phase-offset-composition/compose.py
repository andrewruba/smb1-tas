#!/usr/bin/env python3
"""Compose two observed stock NES 4-2 dry fall signatures and a sixteenth offset."""

import argparse
import importlib.util
import json
from pathlib import Path
import shutil

HERE = Path(__file__).resolve().parent
EXP = HERE.parent
ROOT = HERE.parents[1]
LOCAL = ROOT / "local/experiments"
OUT = LOCAL / "E573"
E568 = EXP / "E568-four-two-y96-direct-roof"
MOVIE = E568 / "candidates/y96-roof.fm2"
WEST = EXP / "E569-four-two-sixteenth-roof-release/candidates/west-7632-support.fm2"
E564_CAP = EXP / "E564-four-two-early-low-pipe-launch/candidates/early-low-pipe.fm2"
BASE_ARCHIVE = LOCAL / "E568/fceux-y96-roof-offscreen"
A14_ARCHIVE = LOCAL / "E568/stair"
BRANCH, TAKEOFF, LOCK, LIP, END = 7455, 7524, 7596, 7627, 7661
DATES = {7630: (7659, 15004), 7631: (7660, 14979)}

spec = importlib.util.spec_from_file_location(
    "earlier_ground", EXP / "E534-four-two-earlier-e278-lip-brake/brake.py"
)
earlier = importlib.util.module_from_spec(spec)
spec.loader.exec_module(earlier)
carry, stairs, roof, corner = earlier.carry, earlier.stairs, earlier.roof, earlier.corner
earlier.OUT, earlier.START, carry.OUT = OUT, LIP, OUT
falls = earlier.turn.envelope.falls


def archive_a14():
    name = "early-a14"
    movie = A14_ARCHIVE / "candidates" / f"{name}.fm2"
    receipt = carry.load(A14_ARCHIVE / "run.json")
    digest = carry.digest(A14_ARCHIVE / "trace.csv")
    assert receipt["status"] == "complete" and digest == receipt["outputs_sha256"]["trace.csv"]
    assert carry.digest(movie) == receipt["candidate_sha256"][movie.name]
    rows = {f: raw for case, f, raw in carry.observed(A14_ARCHIVE)
            if case == name and TAKEOFF-1 <= f <= LOCK}
    assert list(rows) == list(range(TAKEOFF-1, LOCK+1))
    assert (carry.x16(rows[7546]), rows[7546][0xce], rows[7546][0x1d], rows[7546][0x416]) == (
        12113, 32, 0, 40)
    return movie, rows, digest


def authenticate():
    tile_hash = stairs.setup_terrain()
    phase64, digest = carry.pin_samples(MOVIE, BASE_ARCHIVE)
    cap, cap_digest = carry.pin_samples(E564_CAP, LOCAL / "E564/fceux-early-low-pipe-offscreen")
    cold = next(directory for directory in (
        LOCAL / "E569/fceux-west-7632-support-minimal", LOCAL / "E569/fceux-west-7632-support-offscreen"
    ) if (directory / "complete.txt").is_file())
    west, west_digest = carry.pin_samples(WEST, cold)
    old, west_pad, cap_pad = (carry.fm2.read_movie(m)[3] for m in (MOVIE, WEST, E564_CAP))
    assert old[:7523] == cap_pad[:7523]
    assert [f for f in range(1, 7524) if old[f-1] != west_pad[f-1]] == [7456, 7457]
    assert old[:7161] == carry.fm2.read_movie(earlier.SOURCE)[3][:7161]
    assert all(a[::2] == b[::2] for a, b in zip(old, west_pad, strict=True))
    earlier_west = LOCAL / "E564/ground-retune"
    earlier_label = "j7411-a9-ground-1-3"
    receipt = carry.load(earlier_west / "run.json")
    assert receipt["status"] == "complete" and carry.digest(earlier_west / "trace.csv") == receipt["outputs_sha256"]["trace.csv"]
    source = earlier_west / "candidates" / f"{earlier_label}.fm2"
    assert carry.digest(source) == receipt["candidate_sha256"][source.name]
    assert carry.fm2.read_movie(source)[3][:LIP] == west_pad[:LIP]
    west_archive = {f: raw for label, f, raw in carry.observed(earlier_west)
                    if label == earlier_label and LOCK <= f <= LIP}
    assert list(west_archive) == list(range(LOCK, LIP+1)) and west_archive[LIP] == west[LIP]
    west = west_archive | west
    assert phase64[LOCK][0x416] == 64 and west[LOCK][0x416] == 248
    assert falls.signature(64) == falls.signature(248)
    assert falls.signature(40) == falls.signature(0)
    assert falls.signature(64) != falls.signature(40)
    phase40_movie, phase40, phase40_digest = archive_a14()
    assert phase40[TAKEOFF-1] == phase64[TAKEOFF-1]
    for f in range(TAKEOFF, LOCK+1):
        assert stairs.wall.step(stairs.pose(phase40[f-1]), phase40[f][0x6fc]) == stairs.pose(phase40[f])
    for f in range(LIP+1, END+1):
        assert stairs.wall.step(stairs.pose(phase64[f-1]), phase64[f][0x6fc]) == stairs.pose(phase64[f])
        assert stairs.wall.step(stairs.pose(west[f-1]), west[f][0x6fc]) == stairs.pose(west[f])
    control = {f: (cap if f < 7523 else phase64)[f] for f in range(BRANCH, END+1)}
    proof = dict(terrain_sha256=tile_hash, e568_trace_sha256=digest, e564_trace_sha256=cap_digest,
                 e569_trace_sha256=west_digest, e564_west_prefix_sha256=receipt["outputs_sha256"]["trace.csv"],
                 native_a14_trace_sha256=phase40_digest,
                 native_a14_movie_sha256=carry.digest(phase40_movie),
                 a14_first_roof=carry.pose(7546, phase40[7546]),
                 signature_fast=[64, 248], signature_slow=[40, 0])
    return control, west, phase40, proof


def cap_phase(control, low):
    wanted = stairs.pose(control[LOCK]).motion
    active = {stairs.pose(low[TAKEOFF]).motion: (0, b"")}
    checks = 0
    for f in range(TAKEOFF+1, LOCK+1):
        stock = low[f][0x6fc]
        assert stock & 1
        grounded = low[f-1][0x1d] == 0
        following = {}
        for before, (edits, path) in active.items():
            for pad in (stock, stock & ~1):
                motion = roof.advance(before, roof.input_class(pad, grounded, grounded))
                checks += 1
                if motion[0] != 40:
                    continue
                candidate = edits + (pad != stock), path + bytes((pad,))
                current = following.get(motion)
                if current is None or candidate < current:
                    following[motion] = candidate
        assert checks <= 100_000
        active = following
    changes, path = active[wanted]
    assert changes > 0
    inputs = {TAKEOFF: low[TAKEOFF][0x6fc]}
    inputs.update(zip(range(TAKEOFF+1, LOCK+1), path, strict=True))
    summary = dict(checks=checks, final_phases=len(active), exact_lock_motion=wanted,
                   cleared_right=[f for f, pad in inputs.items() if pad != low[f][0x6fc]])
    return inputs, summary


def experiments(control, low, play):
    high_pads, west_pads = (stairs.movie_pads(m) for m in (MOVIE, WEST))
    tuned, prep = cap_phase(control, low)
    sequences = {}
    for name, phase_low, offset in (("fast-west", False, True), ("slow-cap", True, False),
                                    ("slow-west", True, True)):
        inputs = {f: high_pads[f-1].replace(" ", ".") for f in range(BRANCH+1, END+1)}
        if phase_low:
            inputs.update((f, earlier.mask(pad)) for f, pad in tuned.items())
        if offset:
            for f in (7456, 7457):
                inputs[f] = west_pads[f-1].replace(" ", ".")
            for f in range(LOCK+1, 7661):
                inputs[f] = west_pads[f-1].replace(" ", ".")
        sequences[name] = tuple(inputs.values())
    job = carry.job_for(MOVIE, BRANCH, END, sequences.items(), ((BRANCH, END),))
    assert len(job["trials"]) == 3 and job["limits"]["max_emulated_frames"] <= 9000
    tapes, receipt = carry.batch("composition", MOVIE, job, play)
    assert tapes.pop("baseline") == control
    original = carry.fm2.read_movie(MOVIE)[3]
    report = {}
    for name, rows in tapes.items():
        movie = OUT / "composition/candidates" / f"{name}.fm2"
        assert carry.digest(movie) == receipt["candidates"][movie.name]
        exported = carry.fm2.read_movie(movie)[3]
        assert original[:BRANCH] == exported[:BRANCH] and original[END:] == exported[END:]
        assert all(a[::2] == b[::2] for a, b in zip(original, exported, strict=True))
        shifted = name.endswith("west")
        assert carry.x16(rows[LOCK]) == carry.x16(control[LOCK]) - shifted
        assert stairs.pose(rows[LOCK]).motion == stairs.pose(control[LOCK]).motion
        assert rows[LOCK][0x416] == (64 if name == "fast-west" else 40)
        assert rows[LOCK][0x6d6] == 6 and carry.camera(rows[LOCK]) == 770
        roof_date = next(f for f in range(7540, 7597)
                         if rows[f][0x1d] == 0 and rows[f][0xce] == 32)
        release = next(f for f in range(LIP+1, END+1) if rows[f][0x1d] == 2)
        support = next((f for f in range(release+1, END+1)
                        if rows[f][0x1d] == 0 and rows[f][0xce] == 128), None)
        chosen = (roof_date, LOCK, 7631, release, support) if support else (roof_date, LOCK, 7631, release)
        report[name] = dict(movie_sha256=carry.digest(movie),
                            landmarks={f: carry.pose(f, rows[f]) | dict(y_fraction=rows[f][0x416])
                                       for f in chosen},
                            roof=roof_date, release=release, support=support)
    return tapes, report, prep, dict(advances=receipt["advances"], trace_sha256=receipt["trace_sha256"])


def compare_slow(rows, release, terrain):
    height, target = DATES[release]
    x, motion, state, *vertical, sides = corner.pose(rows[LIP])
    assert state == 0 and sides == 255 and vertical == [32, 0, 0, 40]
    speeds = earlier.speed_grant()
    gates = earlier.reverse_ground(x, release, height, target, speeds)
    active = {(x, motion): b""} if (gates[LIP].get(motion[0], 0) >> x) & 1 else {}
    counts, moves, capped = {}, 0, None
    for f in range(LIP+1, height+1):
        if f <= release:
            active, visited = earlier.grounded(active, f, release, gates[f], rows, speeds, vertical)
        else:
            active, visited = earlier.falling(active, f, height, target, rows, terrain)
        counts[f] = len(active)
        moves += visited
        if moves > 2_000_000 or len(active) > 120_000:
            capped = f
            break
        if not active:
            break
    best = min(active, key=lambda p: (p[0], p[1][1]), default=None) if capped is None else None
    return dict(moves=moves, widths=counts, capped=capped, supports=len(active) if not capped else None,
                best_x=best[0]/16 if best else None), (best, active[best]) if best else None


def verify_best(name, release, data, rows, terrain, play):
    at, _ = DATES[release]
    target, history = data
    parent = OUT / "composition/candidates" / f"{name}.fm2"
    _, body, indices, original = carry.fm2.read_movie(parent)
    edits = [dict(frame=f, length=1, buttons=earlier.mask(raw if f <= release else (rows[f][0x6fc] & ~3) | raw))
             for raw, f in zip(history, range(LIP+1, at+1), strict=True)]
    movie = OUT / "best-low-support.fm2"
    materialized = carry.fm2.edited_movie(body, indices, dict(edits=edits))
    if play and not movie.exists():
        movie.write_bytes(materialized)
    assert movie.read_bytes() == materialized
    export = carry.fm2.read_movie(movie)[3]
    assert export[:LIP] == original[:LIP] and export[at:] == original[at:]
    assert all(a[::2] == b[::2] for a,b in zip(original, export, strict=True))
    samples, digest = earlier.original_start(movie, "best-low-support", LIP, at, play)
    assert samples[LIP] == rows[LIP] and corner.pose(samples[at]) == target
    for f in range(LIP+1, at+1):
        assert carry.live(samples[f]) and samples[f][0x6d6] == 6
        assert roof.terrain(samples[f]) == terrain
        assert stairs.wall.step(stairs.pose(samples[f-1]), samples[f][0x6fc]) == stairs.pose(samples[f])
    saved = HERE / "candidates" / "best-low-support.fm2"
    if play and not saved.exists():
        saved.parent.mkdir(exist_ok=True)
        shutil.copyfile(movie, saved)
    assert carry.digest(saved) == carry.digest(movie)
    return dict(movie=saved.name, sha256=carry.digest(saved), trace_sha256=digest,
                support=carry.pose(at, samples[at]), release=carry.pose(release, samples[release]))


def side_comparison(tapes, play):
    first = 7641
    parent = OUT / "composition/candidates/slow-west.fm2"
    fast, slow = (tapes[label] for label in ("fast-west", "slow-west"))
    assert (carry.x16(fast[first]), carry.x16(slow[first]), slow[first][0xce], slow[first][0x57]) == (
        15334, 15334, 51, 251)
    assert (fast[7642][0xce], fast[7642][0x490], slow[7642][0xce], slow[7642][0x490], slow[7642][0x57]) == (
        56, 255, 55, 253, 0)
    plans = [(str(pad), (earlier.mask(pad),) + (".L......",)*(END-first-1)) for pad in range(4)]
    job = carry.job_for(parent, first, END, plans, ((first, END),))
    assert len(job["trials"]) == 4 and job["limits"]["max_emulated_frames"] <= 8_000
    data, run = carry.batch("side", parent, job, play)
    assert data.pop("baseline") == {f:slow[f] for f in range(first, END+1)}
    outcomes = {}
    original = carry.fm2.read_movie(parent)[3]
    for name, samples in data.items():
        movie = OUT / "side/candidates" / f"{name}.fm2"
        assert carry.digest(movie) == run["candidates"][movie.name]
        inputs = carry.fm2.read_movie(movie)[3]
        assert inputs[:first] == original[:first] and inputs[END:] == original[END:]
        assert all(a[::2] == b[::2] for a,b in zip(original, inputs, strict=True))
        assert all(carry.live(raw) and carry.camera(raw) == 770 and raw[0x6d6] == 6 for raw in samples.values())
        phases = [f for f, raw in samples.items() if raw[0x1d] == 0 and raw[0xce] == 128]
        assert phases == [END]
        for f in range(first+1, END+1):
            assert stairs.wall.step(stairs.pose(samples[f-1]), samples[f][0x6fc]) == stairs.pose(samples[f]), (name, f)
        x = carry.x16(samples[END])
        speed = carry.signed(samples[END][0x57])
        grant = sum(min(40, -speed+2*age) for age in range(1, 7710-END+1))
        outcomes[name] = dict(pad=earlier.mask(int(name)), side=carry.pose(7642, samples[7642]),
                              support=carry.pose(END, samples[END]), x_bound_7710=(x-grant)/16)
    winner = min(outcomes, key=lambda name: (outcomes[name]["x_bound_7710"], name))
    movie = OUT / "side/candidates" / f"{winner}.fm2"
    pin, trace = earlier.original_start(movie, "best-side", first, END, play)
    assert pin == data[winner]
    assert outcomes[winner]["support"]["x"] < outcomes["2"]["support"]["x"]
    retained = HERE / "candidates" / "low-phase-side-coast.fm2"
    if play and not retained.exists():
        retained.parent.mkdir(exist_ok=True)
        shutil.copyfile(movie, retained)
    assert carry.digest(retained) == carry.digest(movie)
    return dict(initial=carry.pose(first, slow[first]), native_advances=run["advances"],
                native_trace_sha256=run["trace_sha256"], phases=outcomes, winner=winner,
                pinned=dict(movie=retained.name, movie_sha256=carry.digest(movie), trace_sha256=trace, matching_samples=len(pin)))


def run(play):
    control, west, low, checks = authenticate()
    tapes, observed, prep, native = experiments(control, low, play)
    composition = tapes["fast-west"]
    composed = OUT / "composition/candidates/fast-west.fm2"
    checked, digest = earlier.original_start(composed, "fast-west", BRANCH, 7660, play)
    assert all(checked[f] == composition[f] for f in checked)
    paired = [(carry.x16(composition[f]), carry.x16(west[f])) for f in range(LOCK, 7661)]
    assert all(left == right for left, right in paired)
    assert stairs.pose(composition[7660]).motion == stairs.pose(west[7660]).motion
    comparison = dict(fast_digest=digest, matched_native=len(checked),
                      equal_x_after_lock=len(paired), fast_y_fraction=composition[7660][0x416],
                      e569_y_fraction=west[7660][0x416])
    improved, dry = [], {}
    for label in ("slow-cap", "slow-west"):
        rows = tapes[label]
        terrain = roof.terrain(rows[LIP])
        dry[label] = {}
        for release, (when, cutoff) in DATES.items():
            result, witness = compare_slow(rows, release, terrain)
            dry[label][release] = result
            if witness and witness[0][0] < cutoff:
                improved.append((when, witness[0][0], label, release, witness))
    final = None
    side = None
    if improved:
        _, _, label, release, witness = min(improved)
        final = verify_best(label, release, witness, tapes[label], roof.terrain(tapes[label][LIP]), play)
    else:
        side = side_comparison(tapes, play)
    return dict(controls=checks, cap_match=prep, measurements=observed, native=native,
                composed_fast=comparison, low_phase_checks=dry, improved_support=final, side_sample=side)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--play", action="store_true")
    print(json.dumps(run(parser.parse_args().play), indent=2))
