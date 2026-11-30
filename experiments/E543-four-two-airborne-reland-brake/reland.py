#!/usr/bin/env python3
"""Compare a stock NES 4-2 reland with its airborne steering left open."""

import argparse
import importlib.util
from itertools import product
import json
from pathlib import Path
import shutil

HERE = Path(__file__).resolve().parent
EXP = HERE.parent
ROOT = HERE.parents[1]
LOCAL = ROOT / "local/experiments"
OUT = LOCAL / "E543"
MOVIE = EXP / "E315-four-two-short-hop-corner/candidates/support.fm2"
CONTROL = LOCAL / "E315/fceux-support-001"
E538 = EXP / "E538-four-two-earlier-clean-drop-positions"
ALT = E538 / "candidates/west-support-7628-from-7617.fm2"
ALT_CONTROL = LOCAL / "E538/fceux-west-support-7628-from-7617-minimal"
START, RELAND, END = 7617, 7625, 7656
SHARED_END = 7722
MOUTH_X16 = 812*16 + 15
COHORTS = {7627: (7655, 15270), 7628: (7656, 15179)}
spec = importlib.util.spec_from_file_location("early_ground", EXP / "E534-four-two-earlier-e278-lip-brake/brake.py")
earlier = importlib.util.module_from_spec(spec)
spec.loader.exec_module(earlier)
earlier.OUT = OUT
carry, stairs, corner, roof = earlier.carry, earlier.stairs, earlier.corner, earlier.roof
carry.OUT = OUT


def authenticate():
    terrain_sha = stairs.setup_terrain()
    pinned, digest = carry.pin_samples(MOVIE, CONTROL)
    other, other_digest = carry.pin_samples(ALT, ALT_CONTROL)
    stock = {f: pinned[f] for f in range(START, END+1)}
    source = carry.fm2.read_movie(earlier.SOURCE)[3][:7161]
    assert all(carry.fm2.read_movie(tape)[3][:7161] == source for tape in (MOVIE, ALT))
    assert all(carry.live(ram) and carry.camera(ram) == 770 and ram[0x6d6] == 6
               and ram[0x750:0x752] == bytes((47, 0)) and ram[0x754] == 1
               for ram in stock.values())
    assert (carry.x16(stock[START]), stock[START][0xce], stock[START][0x1d], stock[START][0x57]) == (14953, 0, 1, 40)
    assert (carry.x16(stock[RELAND]), stock[RELAND][0xce], stock[RELAND][0x1d],
            stock[RELAND][0x416]) == (15270, 32, 0, 144)
    assert (carry.x16(stock[7655]), stock[7655][0xce], stock[7655][0x1d], stock[7655][0x57]) == (
        COHORTS[7627][1], 128, 0, 232)
    assert (carry.x16(other[7656]), other[7656][0xce], other[7656][0x1d], other[7656][0x57]) == (
        COHORTS[7628][1], 128, 0, 232)
    for f in range(START+1, END+1):
        assert stairs.wall.step(stairs.pose(stock[f-1]), stock[f][0x6fc]) == stairs.pose(stock[f])
    tiles = roof.terrain(stock[START])
    assert all(roof.terrain(ram) == tiles for ram in stock.values())
    return stock, tiles, dict(movie_sha256=carry.digest(MOVIE), trace_sha256=digest,
                              terrain_sha256=terrain_sha, e538_trace_sha256=other_digest,
                              matched_movement_updates=END-START,
                              start=carry.pose(START, stock[START]), reland=carry.pose(RELAND, stock[RELAND]),
                              original_release=carry.pose(7627, stock[7627]),
                              original_support=carry.pose(7655, stock[7655]))


def incoming_relands(stock):
    initial = stairs.pose(stock[START])
    active = {initial: b""}
    width, checks = {}, 0
    for frame in range(START+1, RELAND+1):
        following = {}
        inherited = stock[frame][0x6fc] & 3
        choices = (inherited, *(choice for choice in range(4) if choice != inherited))
        for pose, history in active.items():
            for direction in choices:
                pad = 64 | direction
                after = stairs.wall.step(pose, pad)
                checks += 1
                if after.sides != 3 or after.state == 0 and frame < RELAND:
                    continue
                if frame == RELAND and (after.state != 0 or after.y != 32):
                    continue
                following.setdefault(after, history+bytes((pad,)))
        assert stairs.pose(stock[frame]) in following
        width[frame] = len(following)
        active = following
    return active, dict(checks=checks, layers=width, relands=len(active),
                       x_range=[min(p.x for p in active)/16, max(p.x for p in active)/16])


def compare(release, relands, stock, tiles):
    date, limit = COHORTS[release]
    speeds = earlier.speed_grant()
    gates = earlier.reverse_ground(carry.x16(stock[START]), release, date, limit, speeds)
    active = {(p.x, p.motion): path for p, path in relands.items()
              if (gates[RELAND].get(p.motion[0], 0) >> p.x) & 1}
    admitted = len(active)
    checks, widths, interrupted = 0, {}, None
    vertical = corner.pose(stock[RELAND])[3:-1]
    assert all((p.y, p.vy, p.force, p.fraction) == tuple(vertical) for p in relands)
    for f in range(RELAND+1, date+1):
        if f <= release:
            active, advances = earlier.grounded(active, f, release, gates[f], stock, speeds, vertical)
        else:
            active, advances = earlier.falling(active, f, date, limit, stock, tiles)
        checks += advances
        widths[f] = len(active)
        if checks > earlier.MOVE_LIMIT or len(active) > earlier.WIDTH_LIMIT:
            interrupted = f
            break
        if release == 7627:
            observed = corner.pose(stock[f])
            assert (observed[:2] if f < release else observed) in active, f
        if not active:
            break
    return active if interrupted is None else {}, dict(
        release=release, support_frame=date, compare_x=limit/16, admitted=admitted, advances=checks,
        widths=widths, interrupted=interrupted, supports=len(active) if interrupted is None else None,
        westmost=min((p[0]/16 for p in active), default=None) if interrupted is None else None,
        forces=sorted({p[1][1] for p in active}) if interrupted is None else None)


def paths_for(release, active, stock):
    landing, comparison = COHORTS[release]
    if not active:
        return None
    reference = corner.pose(stock[landing])
    good = [state for state in active if state[0] < comparison or release == 7627 and state != reference]
    selected = min(good or list(active), key=lambda state: (state[0], state[1][1], active[state]))
    path = active[selected]
    frames = range(START+1, landing+1)
    assert len(path) == len(frames)
    pads = tuple(earlier.mask(pad if f <= release else (stock[f][0x6fc] & ~3) | pad)
                 for pad, f in zip(path, frames, strict=True))
    return pads, selected


def play_paths(stock, selected, play):
    job = carry.job_for(MOVIE, START, END, [(name, item[0]) for name, item in selected.items()], ((START, END),))
    assert 1 <= len(job["trials"]) <= 2 and job["limits"]["max_emulated_frames"] <= 8_000
    samples, receipt = carry.batch("reland", MOVIE, job, play)
    assert samples.pop("baseline") == stock
    original = carry.fm2.read_movie(MOVIE)[3]
    verified = {}
    for name, tape in samples.items():
        release = int(name)
        date, comparator = COHORTS[release]
        movie = OUT / "reland" / "candidates" / f"{name}.fm2"
        assert carry.digest(movie) == receipt["candidates"][movie.name]
        exported = carry.fm2.read_movie(movie)[3]
        assert exported[:START] == original[:START] and exported[date:] == original[date:]
        assert all(a[0] == b[0] and a[2] == b[2] for a, b in zip(original, exported, strict=True))
        assert corner.pose(tape[date]) == selected[name][1]
        assert tape[reland_frame(tape)][0xce] == 32 and reland_frame(tape) == RELAND
        for f in range(START+1, date+1):
            assert stairs.wall.step(stairs.pose(tape[f-1]), tape[f][0x6fc]) == stairs.pose(tape[f])
        assert all(carry.live(tape[f]) and carry.camera(tape[f]) == 770 and tape[f][0x6d6] == 6
                   for f in range(START, date+1))
        raw = tape[date]
        west_gain = comparator-carry.x16(raw)
        max_over_deadline = sum(min(40, 24+2*i) for i in range(1, 7710-date+1))
        verified[name] = dict(movie_sha256=carry.digest(movie), support=carry.pose(date, raw),
                              release=carry.pose(release, tape[release]), reland=carry.pose(RELAND, tape[RELAND]),
                              gain_sixteenths=west_gain, relaxed_x_on_7710=(carry.x16(raw)-max_over_deadline)/16)
    chosen = max(verified, key=lambda name: (verified[name]["gain_sixteenths"],
                                           -verified[name]["relaxed_x_on_7710"]))
    movie = OUT / "reland" / "candidates" / f"{chosen}.fm2"
    pinned, digest = earlier.original_start(movie, f"reland-{chosen}", START, END, play)
    assert pinned == samples[chosen]
    return dict(native_advances=receipt["advances"], native_trace_sha256=receipt["trace_sha256"],
                trials=verified, pinned=dict(tape=chosen, trace_sha256=digest, matching_samples=len(pinned)))


def reland_frame(tape):
    return next(f for f, raw in tape.items() if raw[0x1d] == 0)


def shared_motion(roots, tile, jump, hold):
    dates, moves = {}, 0
    current = roots
    for f in range(7656, SHARED_END+1):
        if f >= 7710 and all(p.x-40 <= MOUTH_X16 for p in current):
            down = [stairs.wall.step(p, 4) for p in current]
            moves += len(down)
            if all(earlier.return_path.mouth(p, tile) for p in down):
                dates[f] = down
                return f, dates, moves
        pad = 66 | (128 if jump <= f < jump+hold else 0)
        current = [stairs.wall.step(p, pad) for p in current]
        moves += len(current)
        dates[f] = current
        if f >= jump and any(p.state == 0 and not (p.y == 128 and 788 <= p.x//16 <= 828)
                             or p.y > 192 for p in current):
            break
    return None, dates, moves


def shared_return(stock, physical, play):
    target = physical["pinned"]["tape"]
    assert target == "7627"
    candidate = OUT / "reland/candidates" / f"{target}.fm2"
    local, _ = earlier.original_start(candidate, f"reland-{target}", START, END, False)
    for checkpoint in (7625, 7627, 7655):
        inherited, adjusted = stairs.pose(stock[checkpoint]), stairs.pose(local[checkpoint])
        assert inherited.x-adjusted.x == 4 and inherited._replace(x=adjusted.x) == adjusted
    tile, _ = earlier.return_path.terrain()
    roots = [stairs.pose(stock[7655]), stairs.pose(local[7655])]
    assert roots[0]._replace(x=roots[1].x) == roots[1]
    successes, checks = [], 0
    for launch, held in product(range(7671, 7675), (16, 17)):
        latch, prefix, step_count = shared_motion(roots, tile, launch, held)
        checks += step_count
        if latch:
            lead = prefix[7710][0].x-prefix[7710][1].x
            successes.append((latch, -lead, launch, held, prefix))
    assert checks <= 1_200
    if not successes:
        return dict(model_updates=checks, common_mouths=0)
    latch, negative_lead, launch, held, model = min(successes)
    once = {f: 66 | (128 if launch <= f < launch+held else 0) for f in range(7656, latch)}
    once[latch] = 4
    proof = {}
    for i, (label, source) in enumerate((("e315", MOVIE), ("e543", candidate))):
        _, lines, indices, initial = carry.fm2.read_movie(source)
        shared = OUT / f"common-return-{label}.fm2"
        edits = [dict(frame=f, length=1, buttons=earlier.mask(pad)) for f, pad in once.items()]
        materialized = carry.fm2.edited_movie(lines, indices, dict(edits=edits))
        if play and not shared.exists():
            shared.write_bytes(materialized)
        assert shared.read_bytes() == materialized
        exported = carry.fm2.read_movie(shared)[3]
        assert initial[:7655] == exported[:7655] and initial[latch:] == exported[latch:]
        assert all(a[0] == b[0] and a[2] == b[2] for a, b in zip(initial, exported, strict=True))
        actual, digest = earlier.original_start(shared, f"common-{label}", 7655, SHARED_END, play)
        inherited = stock[7655] if i == 0 else local[7655]
        assert actual[7655] == inherited
        for f in range(7656, latch+1):
            assert stairs.pose(actual[f]) == model[f][i]
        assert (actual[latch-1][0x0e], actual[latch][0x0e]) == (8, 3)
        assert earlier.return_path.trim.world_eight(actual[latch])
        proof[label] = dict(movie_sha256=carry.digest(shared), trace_sha256=digest,
                            matched_moves=latch-7655, x_7710=carry.x16(actual[7710])/16,
                            x_at_down=carry.x16(actual[latch])/16)
    saved = HERE / "candidates" / "earlier-air-reland.fm2"
    if play and not saved.exists():
        saved.parent.mkdir(exist_ok=True)
        shutil.copyfile(shared, saved)
    assert carry.digest(saved) == proof["e543"]["movie_sha256"]
    return dict(model_updates=checks, common_mouths=len(successes), launch=launch, hold=held,
                actual_latch=latch, west_lead_16=-negative_lead, proof=proof, retained=saved.name)


def run(play):
    stock, tiles, proof = authenticate()
    relands, before = incoming_relands(stock)
    results, schedules = {}, {}
    for release in COHORTS:
        active, report = compare(release, relands, stock, tiles)
        results[release] = report
        schedule = paths_for(release, active, stock)
        if schedule:
            schedules[str(release)] = schedule
    verified = play_paths(stock, schedules, play)
    return dict(control=proof, incoming=before, ordered_falls=results, physical=verified,
                shared_return=shared_return(stock, verified, play))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--play", action="store_true")
    print(json.dumps(run(parser.parse_args().play), indent=2))
