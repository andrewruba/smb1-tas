#!/usr/bin/env python3
"""Open earlier air steering for the measured stock 4-2 frame-7626 roof reland."""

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
OUT = LOCAL / "E548"
E253 = EXP / "E253-four-two-earlier-roof-reland"
MOVIE = E253 / "candidates/best-support.fm2"
SECOND = E253 / "candidates/early-reland.fm2"
START, RELAND, END = 7614, 7626, 7656
RETURN_END = 7724
DATES = {7627: (7655, 15266), 7628: (7656, 15289)}
spec = importlib.util.spec_from_file_location(
    "incoming_relands", EXP / "E543-four-two-airborne-reland-brake/reland.py"
)
base = importlib.util.module_from_spec(spec)
spec.loader.exec_module(base)
earlier, stairs, carry, corner, roof = base.earlier, base.stairs, base.carry, base.corner, base.roof
base.START = earlier.START = START
base.RELAND = RELAND
base.OUT = earlier.OUT = carry.OUT = OUT


def authenticate():
    terrain_hash = stairs.setup_terrain()
    stock, digest = carry.pin_samples(MOVIE, LOCAL / "E253/fceux-best-support-001")
    second, second_digest = carry.pin_samples(SECOND, LOCAL / "E253/fceux-early-reland-001")
    source = carry.fm2.read_movie(earlier.SOURCE)[3]
    original, sibling = (carry.fm2.read_movie(movie)[3] for movie in (MOVIE, SECOND))
    assert original[:7161] == source[:7161]
    assert original[:START] == sibling[:START] and stock[START] == second[START]
    start_pose = stairs.pose(stock[START])
    assert (start_pose.x, start_pose.y, start_pose.state, start_pose.motion[:4]) == (14833, -14, 1, (40, 24, 40, 1))
    expected = [(15267, 31, 248), (15288, 34, 80)]
    terrain = roof.terrain(stock[START])
    for example, (x, raw, force) in zip((stock, second), expected, strict=True):
        assert (carry.x16(example[RELAND]), example[RELAND][0xce], example[RELAND][0x1d],
                example[RELAND][0x57], example[RELAND][0x705], example[RELAND][0x416]) == (
                    x, 32, 0, raw, force, 192)
        for frame in range(START+1, END+1):
            ram = example[frame]
            assert (ram[0x75f], ram[0x75c], ram[0x0e], ram[0x6d6], carry.camera(ram)) == (3, 1, 8, 6, 770)
            assert roof.terrain(ram) == terrain
            assert stairs.wall.step(stairs.pose(example[frame-1]), ram[0x6fc]) == stairs.pose(ram)
    assert (carry.x16(stock[END]), stock[END][0xce], stock[END][0x1d], stock[END][0x57]) == (15289, 128, 0, 233)
    proof = dict(terrain_sha256=terrain_hash, pinned_source_prefix=7161, matched_movement=2*(END-START),
                 best_control=dict(movie_sha256=carry.digest(MOVIE), trace_sha256=digest,
                                   support=carry.pose(END, stock[END])),
                 early_control=dict(movie_sha256=carry.digest(SECOND), trace_sha256=second_digest),
                 original_relands=[carry.pose(RELAND, raw[RELAND]) for raw in (stock, second)],
                 starting_pose=carry.pose(START, stock[START]) | dict(signed_y=start_pose.y))
    return {f: stock[f] for f in range(START, END+1)}, terrain, proof


def cohort(release, relands, stock, terrain):
    landing, ceiling = DATES[release]
    speeds = earlier.speed_grant()
    gates = earlier.reverse_ground(carry.x16(stock[START]), release, landing, ceiling, speeds)
    active = {(p.x, p.motion): path for p, path in relands.items()
              if (gates[RELAND].get(p.motion[0], 0) >> p.x) & 1}
    counted, widths, capped = 0, {}, None
    eligible = len(active)
    vertical = corner.pose(stock[RELAND])[3:-1]
    assert all((p.y, p.vy, p.force, p.fraction) == tuple(vertical) for p in relands)
    for frame in range(RELAND+1, landing+1):
        if frame <= release:
            active, advances = earlier.grounded(active, frame, release, gates[frame], stock, speeds, vertical)
        else:
            active, advances = earlier.falling(active, frame, landing, ceiling, stock, terrain)
        counted += advances
        widths[frame] = len(active)
        if counted > earlier.MOVE_LIMIT or len(active) > earlier.WIDTH_LIMIT:
            capped = frame
            break
        if not active:
            break
    choice = min(active, key=lambda phase: (phase[0], phase[1][1], active[phase]), default=None) if capped is None else None
    report = dict(release=release, landing=landing, comparator_x=ceiling/16, initial_relands=eligible,
                  advances=counted, width=max(widths.values()), samples_by_frame=widths, capped=capped,
                  terminal=len(active) if capped is None else None,
                  best=dict(x=choice[0]/16, motion=choice[1]) if choice else None)
    return report, (choice, active[choice]) if choice else None


def native(stock, choices, play):
    paths = []
    for label, (state, history) in choices.items():
        release, (landing, _) = int(label), DATES[int(label)]
        pad = tuple(earlier.mask(raw if f <= release else (stock[f][0x6fc] & ~3) | raw)
                    for raw, f in zip(history, range(START+1, landing+1), strict=True))
        paths.append((label, pad))
    job = carry.job_for(MOVIE, START, END, paths, ((START, END),))
    assert len(job["trials"]) <= 2 and job["limits"]["max_emulated_frames"] <= 8000
    tracks, proof = carry.batch("early-reland", MOVIE, job, play)
    assert tracks.pop("baseline") == stock
    original = carry.fm2.read_movie(MOVIE)[3]
    results = {}
    candidates = {}
    for name, trace in tracks.items():
        release = int(name)
        date, _ = DATES[release]
        movie = OUT / "early-reland/candidates" / f"{name}.fm2"
        actual = carry.fm2.read_movie(movie)[3]
        assert actual[:START] == original[:START] and actual[date:] == original[date:]
        assert all(a[0] == b[0] and a[2] == b[2] for a, b in zip(actual, original, strict=True))
        assert carry.digest(movie) == proof["candidates"][movie.name]
        assert corner.pose(trace[date]) == choices[name][0]
        assert staircase_checks(trace, date)
        raw = stairs.pose(trace[date])
        ceiling = raw.x - sum(min(40, -raw.motion[0]+2*age) for age in range(1, 7710-date+1))
        results[name] = dict(reland=carry.pose(RELAND, trace[RELAND]), release=carry.pose(release, trace[release]),
                             support=carry.pose(date, trace[date]), relaxed_x_on_7710=ceiling/16)
        candidates[name] = movie
    leading = min(results, key=lambda label: results[label]["relaxed_x_on_7710"])
    mapped, digest = earlier.original_start(candidates[leading], f"changed-{leading}", START, END, play)
    assert mapped == tracks[leading]
    return dict(advances=proof["advances"], native_trace_sha256=proof["trace_sha256"], trials=results,
                pinned=dict(tape=leading, trace_sha256=digest, matched_samples=len(mapped),
                            movie_sha256=carry.digest(candidates[leading])))


def staircase_checks(samples, end):
    supports = [f for f, raw in samples.items() if f <= end and not raw[0x1d]]
    assert supports[0] == RELAND and samples[RELAND][0xce] == 32
    assert all(carry.live(samples[f]) and carry.camera(samples[f]) == 770 and samples[f][0x6d6] == 6
               for f in range(RELAND, end+1))
    return all(stairs.wall.step(stairs.pose(samples[f-1]), samples[f][0x6fc]) == stairs.pose(samples[f])
               for f in range(START+1, end+1))


def model_pair(roots, tile, jump, held):
    current, ledger = roots, {}
    checks = 0
    for f in range(END+1, RETURN_END+1):
        if f >= 7710 and all(pose.x-40 <= base.MOUTH_X16 for pose in current):
            down = tuple(stairs.wall.step(pose, 4) for pose in current)
            checks += len(down)
            if all(earlier.return_path.mouth(pose, tile) for pose in down):
                ledger[f] = down
                return f, ledger, checks
        pad = 66 | (128 if jump <= f < jump+held else 0)
        current = tuple(stairs.wall.step(pose, pad) for pose in current)
        ledger[f] = current
        checks += len(current)
        if f >= jump and any(pose.y > 192 or pose.state == 0 and not (pose.y == 128 and 788 <= pose.x//16 <= 828)
                             for pose in current):
            break
    return None, ledger, checks


def verify_common(stock, local, start_movie, jump, hold, latch, ledger, play):
    buttons = [dict(frame=f, length=1,
                    buttons=earlier.mask(4 if f == latch else 66 | (128 if jump <= f < jump+hold else 0)))
               for f in range(END+1, latch+1)]
    pinned = {}
    sources = (("e253", MOVIE, stock), ("e548", start_movie, local))
    for index, (label, parent, parent_trace) in enumerate(sources):
        _, lines, indices, rows = carry.fm2.read_movie(parent)
        generated = carry.fm2.edited_movie(lines, indices, dict(edits=buttons))
        comparison = OUT / f"common-return-{label}.fm2"
        if play and not comparison.exists():
            comparison.write_bytes(generated)
        assert comparison.read_bytes() == generated
        changed = carry.fm2.read_movie(comparison)[3]
        assert rows[:END] == changed[:END] and rows[latch:] == changed[latch:]
        assert all(a[0] == b[0] and a[2] == b[2] for a, b in zip(rows, changed, strict=True))
        raw, digest = earlier.original_start(comparison, f"common-{label}", END, RETURN_END, play)
        assert raw[END] == parent_trace[END]
        assert all(stairs.pose(raw[f]) == ledger[f][index] for f in range(END+1, latch+1))
        assert (raw[latch-1][0x0e], raw[latch][0x0e]) == (8, 3)
        assert earlier.return_path.trim.world_eight(raw[latch])
        pinned[label] = dict(movie_sha256=carry.digest(comparison), trace_sha256=digest,
                             x_7710=carry.x16(raw[7710])/16, x_at_latch=carry.x16(raw[latch])/16,
                             modeled_moves=latch-END)
    return pinned


def verify_earlier_down(latch, tile, play):
    source = OUT / "common-return-e548.fm2"
    control, _ = earlier.original_start(source, "common-e548", END, RETURN_END, False)
    targets = []
    for frame in range(7710, latch):
        foot = stairs.wall.step(stairs.pose(control[frame-1]), 4)
        if earlier.return_path.mouth(foot, tile):
            targets.append((frame, foot))
    if not targets:
        return None
    frame, expected = targets[0]
    assert frame == 7716
    _, lines, indices, old = carry.fm2.read_movie(source)
    movie = OUT / f"earlier-down-{frame}.fm2"
    generated = carry.fm2.edited_movie(lines, indices, dict(edits=[dict(frame=frame, length=1, buttons="..D.....")]))
    if play and not movie.exists():
        movie.write_bytes(generated)
    assert movie.read_bytes() == generated
    changed = carry.fm2.read_movie(movie)[3]
    assert changed[:frame-1] == old[:frame-1] and changed[frame:] == old[frame:]
    assert old[frame-1][::2] == changed[frame-1][::2]
    samples, digest = earlier.original_start(movie, f"earlier-down-{frame}", END, RETURN_END, play)
    assert all(samples[f] == control[f] for f in range(END, frame))
    assert stairs.pose(samples[frame]) == expected
    assert (samples[frame-1][0x0e], samples[frame][0x0e]) == (8, 3)
    assert earlier.return_path.trim.world_eight(samples[frame])
    saved = HERE / "candidates" / f"earlier-brake-world-eight-{frame}.fm2"
    if play and not saved.exists():
        saved.parent.mkdir(exist_ok=True)
        shutil.copyfile(movie, saved)
    assert carry.digest(saved) == carry.digest(movie)
    return dict(retained=saved.name, latch=frame, x_at_latch=expected.x/16,
                movie_sha256=carry.digest(saved), trace_sha256=digest, matched_before_down=frame-END)


def common_return(stock, proof, play):
    label = proof["pinned"]["tape"]
    assert label == "7628"
    movie = OUT / "early-reland/candidates" / f"{label}.fm2"
    local, _ = earlier.original_start(movie, f"changed-{label}", START, END, False)
    tile, _ = earlier.return_path.terrain()
    roots = (stairs.pose(stock[END]), stairs.pose(local[END]))
    moves, choices = 0, []
    for jump, held in product(range(7672, 7676), (16, 17)):
        latch, ledger, used = model_pair(roots, tile, jump, held)
        moves += used
        if latch:
            west_lead = ledger[7710][0].x-ledger[7710][1].x
            choices.append((latch, -west_lead, jump, held, ledger))
    assert moves <= 1_300
    if not choices:
        return dict(checks=moves, common_mouths=0)
    latch, negative_lead, jump, held, ledger = min(choices)
    witnesses = verify_common(stock, local, movie, jump, held, latch, ledger, play)
    return dict(checks=moves, common_mouths=len(choices), jump=jump, held=held, live_latch=latch,
                gain_sixteenths=-negative_lead, pinned=witnesses,
                earlier_down=verify_earlier_down(latch, tile, play))


def run(play):
    stock, terrain, controllers = authenticate()
    relands, incoming = base.incoming_relands(stock)
    gates, candidates = {}, {}
    for release in DATES:
        result, candidate = cohort(release, relands, stock, terrain)
        gates[release] = result
        if candidate and (release == 7628 or candidate[0][0] < DATES[release][1]):
            candidates[str(release)] = candidate
    physical = native(stock, candidates, play) if candidates else None
    shared = common_return(stock, physical, play) if physical else None
    return dict(controls=controllers, air_to_relands=incoming, runoffs=gates, native=physical, common_return=shared)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--play", action="store_true")
    print(json.dumps(run(parser.parse_args().play), indent=2))
