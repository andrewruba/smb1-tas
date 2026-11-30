#!/usr/bin/env python3
"""Compare actual stock NES controller histories around two direct roof-hop corners."""

import argparse
import importlib.util
import json
from pathlib import Path
import shutil


HERE = Path(__file__).resolve().parent
EXP = HERE.parent
ROOT = HERE.parents[1]
LOCAL = ROOT / "local/experiments"
OUT = LOCAL / "E585"
GATE = 7710
LIMIT = 7663
WALL_X = 979*16
ORIGINS = {
    "E330": ("E330-four-two-late-short-roof-hop", 7628, 7658, (15239, 8, 18, 2, 144), (15160, -16)),
    "E338": ("E338-four-two-facing-roof-hop", 7635, 7662, (15290, 18, 12, 3, 96), (15033, -24)),
}

spec = importlib.util.spec_from_file_location(
    "short_roof_corner", EXP / "E534-four-two-earlier-e278-lip-brake/brake.py"
)
earlier = importlib.util.module_from_spec(spec)
spec.loader.exec_module(earlier)
carry, stairs, roof = earlier.carry, earlier.stairs, earlier.roof
earlier.OUT = carry.OUT = OUT


def pose_sample(frame, pose):
    return dict(frame=frame, x=pose.x/16, y=pose.y, speed=pose.motion[0],
                force=pose.motion[1], facing=pose.motion[3], moving=pose.motion[4],
                state=pose.state, vertical_speed=pose.vy, fall_force=pose.fall,
                vertical_fraction=pose.fraction, side_mask=pose.sides)


def score(frame, pose):
    grant = sum(min(40, -pose.motion[0]+2*age) for age in range(1, GATE-frame+1))
    return pose.x-grant


def shaft_dates(clearance, pose):
    # Read the fall dates in the open shaft east of the pipe.
    pose = pose._replace(x=970*16, motion=(0, *pose.motion[1:]))
    positions = {}
    for f in range(clearance+1, LIMIT+1):
        pose = stairs.wall.step(pose, 0)
        assert pose.state == 1 and pose.vy == 4 and pose.x == 970*16 and pose.sides == 3
        positions[f] = pose.y
    return [f for f, y in positions.items() if 128 <= y <= 132]


def score_floor(frame, pose, dates):
    x, raw = pose.x, pose.motion[0]
    bounds = []
    for f in range(frame+1, max(dates)+1):
        acceleration = 1 if raw < 0 and pose.motion[3] == 2 else 2
        raw = max(-24, raw-acceleration)
        x += raw
        if f in dates:
            bounds.append(x-sum(min(40, -raw+2*age) for age in range(1, GATE-f+1)))
    return min(bounds, default=float("inf"))


def later_air(clear, stock, clearance, support, reference):
    dates = shaft_dates(clearance, stairs.pose(stock[clearance]))
    assert support == dates[0]
    assert min(p.x for p in clear)-24*(max(dates)-clearance) >= 916*16
    terrain = roof.terrain(stock[clearance])
    assert all(not terrain[col, row] for col in range(57,62) for row in range(5,10))
    target = score(*reference)-1
    active = {pose: path for pose, path in clear.items() if score_floor(clearance, pose, dates) <= target}
    initial = len(active)
    moves, widths, capped, qualifying = 0, {}, None, {}
    for f in range(clearance+1, max(dates)+1):
        if not active:
            break
        following = {}
        for pose, history in active.items():
            for lr in range(4):
                pad = stock[f][0x6fc] & ~3 | lr
                effects = stairs.wall.horizontal.input_class(pad, False, False)
                provisional = pose.x + stairs.wall.horizontal_move(pose.motion, effects, pose.sides)[0]
                moves += 1
                if provisional >= WALL_X:
                    continue
                after = stairs.wall.step(pose, pad)
                path = history+bytes((pad,))
                if (f in dates and not after.state and after.y == 128 and 916*16 <= after.x < 957*16
                        and score(f, after) <= target):
                    qualifying.setdefault((f, after), path)
                elif after.state and score_floor(f, after, dates) <= target:
                    following.setdefault(after, path)
        active = following
        widths[f] = len(active)
        if moves > 1_500_000 or len(active) > 150_000:
            capped = f
            break
    report = dict(dates=dates, initial=initial, target=target/16, moves=moves, widths=widths,
                  capped=capped, qualifying=len(qualifying))
    if not qualifying or capped is not None:
        return report, None
    f, best = min(qualifying, key=lambda key: (score(*key), key))
    report.update(best_support=pose_sample(f, best), favorable_x_7710=score(f, best)/16)
    return report, (f, best, qualifying[f,best])


def control(movie, archive, branch, end, geometry):
    rows, digest = carry.pin_samples(movie, archive)
    for f in range(branch, end+1):
        ram = rows[f]
        assert carry.live(ram) and (carry.camera(ram), ram[0x6d6], ram[0x754]) == (770, 6, 1)
        assert ram[0x750:0x752] == bytes((47, 0)) and roof.terrain(ram) == geometry
        assert all(slot == 0 for slot in ram[0xf:0x15])
        if f > branch:
            assert stairs.wall.step(stairs.pose(rows[f-1]), ram[0x6fc]) == stairs.pose(ram), f
    return rows, digest


def authenticate():
    terrain = stairs.setup_terrain()
    support_movie = EXP / "E579-four-two-earlier-west-offset-turn/candidates/earlier-offset-support.fm2"
    main, main_digest = carry.pin_samples(support_movie, LOCAL / "E579/fceux-earlier-offset-support-minimal")
    base = stairs.pose(main[7660])
    assert (base.x, base.motion[0], base.y, base.state) == (14969, -24, 128, 0)
    e518 = EXP / "E518-four-two-early-high-pipe-chain/candidates/third-high-pipe-repaired-suffix.fm2"
    reference, ref_hash = carry.pin_samples(e518, LOCAL / "E518/fceux-repaired-minimal")
    best = stairs.pose(reference[7659])
    assert (best.x, best.motion[0], best.y, best.state) == (15004, -24, 128, 0)
    sources, source_hash = carry.pin_samples(earlier.SOURCE, LOCAL / "E122/fceux-retimed-roof-001")
    assert sources[7161][0x0e] == 3 and sources[7161][0x6ff] == 0
    assert all(sources[f][0x750:0x752] == bytes((47, 0)) for f in range(7161, 7237))
    assert (sources[7235][0x0e], sources[7236][0x0e], carry.x16(sources[7236]), sources[7236][0xce]) == (
        7, 8, 384, 176)
    pieces = carry.fm2.read_movie(earlier.SOURCE)[3][:7236]
    loaded = roof.terrain(main[7660])
    controls, evidence = {}, {}
    for name, (directory, branch, end, origin, landing) in ORIGINS.items():
        movie = EXP / directory / "candidates/best-support.fm2"
        archive = LOCAL / name / "fceux-best-support-001"
        stock, trace = control(movie, archive, branch, LIMIT, loaded)
        inputs = carry.fm2.read_movie(movie)[3]
        assert inputs[:7236] == pieces
        first, last = (stairs.pose(stock[f]) for f in (branch, end))
        assert (first.x, first.y, first.motion[0], first.motion[3], first.fall) == origin
        assert (last.x, last.motion[0]) == landing and (last.y, last.state) == (128, 0)
        assert all(stairs.pose(stock[f]).state == 1 for f in range(branch, end))
        clearance = next(f for f, ram in stock.items() if f >= branch and stairs.pose(ram).y >= 56)
        assert stock[clearance][0x490] == 255 and stock[clearance][0x6fc] & 3 == 2
        controls[name] = movie, stock, branch, end, clearance
        evidence[name] = dict(movie_sha256=carry.digest(movie), trace_sha256=trace,
                              initial=pose_sample(branch, first), clearance=pose_sample(clearance, stairs.pose(stock[clearance])),
                              support=pose_sample(end, last), favorable_x_7710=score(end, last)/16,
                              verified_ordered_moves=LIMIT-branch)
    assert (carry.x16(controls["E338"][1][7644]), controls["E338"][1][7644][0xce],
            controls["E338"][1][7644][0x57]) == (15329, 54, 254)
    return controls, dict(terrain_sha256=terrain, early_room_trace=source_hash,
                          e579=dict(favorable_x_7710=score(7660, base)/16, trace_sha256=main_digest),
                          e518=dict(favorable_x_7710=score(7659, best)/16, trace_sha256=ref_hash),
                          matched=evidence)


def steer(stock, first, clearance, end):
    active = {stairs.pose(stock[first]): b""}
    moves, widths, capped = 0, {}, None
    for f in range(first+1, clearance+1):
        inherited = stock[f][0x6fc]
        choices = (inherited, *(inherited & ~3 | lr for lr in range(4) if lr != inherited & 3))
        following = {}
        for pose, history in active.items():
            for pad in choices:
                effects = stairs.wall.horizontal.input_class(pad, False, False)
                provisional = pose.x + stairs.wall.horizontal_move(pose.motion, effects, pose.sides)[0]
                moves += 1
                if provisional >= WALL_X:
                    continue
                outcome = stairs.wall.step(pose, pad)
                if not outcome.state:
                    continue
                assert (outcome.y < 56) == (f < clearance)
                following.setdefault(outcome, history+bytes((pad,)))
        active = following
        widths[f] = len(active)
        assert stairs.pose(stock[f]) in active
        if moves > 600_000 or len(active) > 100_000:
            capped = f
            break
    results = dict(moves=moves, peak=max(widths.values()), widths=widths, capped=capped)
    if capped is not None:
        return results, None
    arrived, bypassed = {}, 0
    for before, prefix in active.items():
        history = prefix
        after = before
        for f in range(clearance+1, LIMIT+1):
            pad = stock[f][0x6fc]
            assert pad & 3 == 2
            history += bytes((pad,))
            after = stairs.wall.step(after, pad)
            moves += 1
            if not after.state and after.y == 128 and 916*16 <= after.x < 957*16:
                arrived.setdefault((f, after), (before, history))
                break
            if not after.state or after.y > 132:
                bypassed += 1
                break
        if moves > 600_000:
            results.update(moves=moves, capped=f)
            return results, None
    reference = (end, stairs.pose(stock[end]))
    assert reference in arrived
    x_best, pose_best, best_history = min(
        (score(f, pose), (f, pose), meta) for (f, pose), meta in arrived.items())
    landed, supported = pose_best
    at_clear, path = best_history
    gain = score(*reference)-x_best
    results.update(moves=moves, supports=len(arrived), bypassed=bypassed,
                   best_clearance=pose_sample(clearance, at_clear), best_support=pose_sample(landed, supported),
                   favorable_x_7710=x_best/16, gain_sixteenths=gain)
    other, better = later_air(active, stock, clearance, end, reference)
    results["independent_later_air"] = other
    best = (landed, supported, path) if gain else None
    if better and (best is None or score(*better[:2]) < score(*best[:2])):
        best = better
    return results, best


def retain(name, control_data, best, play):
    movie, stock, branch, _, clearance = control_data
    end, outcome, path = best
    schedule = tuple(map(earlier.mask, path))
    job = carry.job_for(movie, branch, end, (("new-corner", schedule),), ((branch, end),))
    assert job["limits"]["max_emulated_frames"] <= 8_100
    data, receipt = carry.batch("short-hop", movie, job, play)
    assert data["baseline"] == {f: stock[f] for f in range(branch, end+1)}
    observed = data["new-corner"]
    assert observed[branch] == stock[branch] and stairs.pose(observed[end]) == outcome
    for f in range(branch+1, end+1):
        ram = observed[f]
        assert carry.live(ram) and (carry.camera(ram), ram[0x6d6]) == (770, 6)
        assert stairs.wall.step(stairs.pose(observed[f-1]), ram[0x6fc]) == stairs.pose(ram), f
        assert ram[0x6fc] == path[f-branch-1]
    tape = OUT / "short-hop/candidates/new-corner.fm2"
    assert receipt["candidates"][tape.name] == carry.digest(tape)
    old, pads = (carry.fm2.read_movie(m)[3] for m in (movie, tape))
    assert old[:branch] == pads[:branch] and old[end:] == pads[end:]
    assert all(a[::2] == b[::2] for a,b in zip(old, pads, strict=True))
    replay, digest = earlier.original_start(tape, "new-corner", branch, end, play)
    assert replay == observed
    saved = HERE / "candidates/corner-coast-support.fm2"
    if play and not saved.exists():
        saved.parent.mkdir(exist_ok=True)
        shutil.copyfile(tape, saved)
    assert carry.digest(tape) == carry.digest(saved)
    return dict(origin=name, movie=saved.name, movie_sha256=carry.digest(tape), trace_sha256=digest,
                native_advances=receipt["advances"], matching_ram_samples=len(replay),
                changed_inputs={f: earlier.mask(replay[f][0x6fc]) for f in range(branch+1, end+1)
                                if replay[f][0x6fc] != stock[f][0x6fc]},
                clearance=carry.pose(clearance, replay[clearance]), support=carry.pose(end, replay[end]))


def run(play):
    controls, receipts = authenticate()
    results, useful = {}, []
    for name, (_, rows, first, end, clearance) in controls.items():
        result, witness = steer(rows, first, clearance, end)
        results[name] = result
        if witness:
            useful.append((score(*witness[:2]), name, witness))
    pin = None
    if useful:
        _, name, best = min(useful)
        pin = retain(name, controls[name], best, play)
    return dict(controls=receipts, model=results, pin=pin)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--play", action="store_true")
    print(json.dumps(run(parser.parse_args().play), indent=2))
