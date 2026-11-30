#!/usr/bin/env python3
"""Change the earlier airborne steering into the stock NES 4-2 slow reland."""

import argparse
import importlib.util
import json
from pathlib import Path
import shutil

HERE = Path(__file__).resolve().parent
EXP = HERE.parent
ROOT = HERE.parents[1]
LOCAL = ROOT / "local/experiments"
OUT = LOCAL / "E565"
PARENT = EXP / "E253-four-two-earlier-roof-reland/candidates/slow-support.fm2"
ROOT_TRACE = LOCAL / "E253/fceux-slow-support-001"
START, RELAND, END = 7614, 7631, 7661
DATES = {7632: (7660, 15082), 7633: (7661, 15042)}
DIRECT_SUPPORT = 7655

spec = importlib.util.spec_from_file_location("fall_after_reland",
    EXP / "E548-four-two-7626-reland-brake/edge.py")
edge = importlib.util.module_from_spec(spec)
spec.loader.exec_module(edge)
carry, stairs, corner, roof, incoming = edge.carry, edge.stairs, edge.corner, edge.roof, edge.base
edge.OUT = incoming.OUT = edge.earlier.OUT = carry.OUT = OUT
edge.MOVIE, edge.START, edge.RELAND, edge.END = PARENT, START, RELAND, END
edge.DATES = DATES
incoming.START, incoming.RELAND, edge.earlier.START = START, RELAND, START


def authenticate():
    terrain_sha = stairs.setup_terrain()
    stock, digest = carry.pin_samples(PARENT, ROOT_TRACE)
    assert carry.fm2.read_movie(PARENT)[3][:7161] == carry.fm2.read_movie(edge.earlier.SOURCE)[3][:7161]
    pose = stairs.pose(stock[START])
    assert (pose.x, pose.y, pose.state, *pose.motion[:4]) == (14832, -33, 1, 40, 196, 40, 2)
    first_roof = next(f for f in range(START, 7663) if stock[f][0x1d] == 0)
    assert first_roof == RELAND
    assert (carry.x16(stock[RELAND]), stock[RELAND][0xce], stock[RELAND][0x57], stock[RELAND][0x416]) == (
        15275, 32, 13, 168)
    assert (carry.x16(stock[7662]), stock[7662][0xce], stock[7662][0x1d], stock[7662][0x57]) == (
        15002, 128, 0, 232)
    tiles = roof.terrain(stock[START])
    for f in range(START+1, 7663):
        raw = stock[f]
        assert (raw[0x75f], raw[0x75c], raw[0x0e], raw[0x6d6], carry.camera(raw)) == (3, 1, 8, 6, 770)
        assert roof.terrain(raw) == tiles
        assert stairs.wall.step(stairs.pose(stock[f-1]), raw[0x6fc]) == stairs.pose(raw), f
    zero = EXP / "E556-four-two-zero-fall-return-phases/candidates/zero-fall-return.fm2"
    zero_archive = next(folder for folder in (
        LOCAL / "E556/fceux-return-force-0", LOCAL / "E556/fceux-return-force-0-retry"
    ) if (folder / "complete.txt").is_file())
    baseline, zero_trace = carry.pin_samples(zero, zero_archive)
    assert (carry.x16(baseline[7660]), baseline[7660][0xce], baseline[7660][0x1d],
            baseline[7660][0x57]) == (14980, 128, 0, 232)
    return {f: stock[f] for f in range(START, END+1)}, tiles, dict(
        movie_sha256=carry.digest(PARENT), trace_sha256=digest, terrain_sha256=terrain_sha,
        signed_start_y=pose.y, start=carry.pose(START, stock[START]),
        reland=carry.pose(RELAND, stock[RELAND]), release=carry.pose(7634, stock[7634]),
        support=carry.pose(7662, stock[7662]), checked_updates=7662-START,
        earlier_same_date_trace=zero_trace)


def projected_x(pose):
    return pose.x-sum(min(40, -pose.motion[0]+2*age) for age in range(1, 7710-DIRECT_SUPPORT+1))


def direct_descent(stock, budget):
    active = {stairs.pose(stock[START]): b""}
    checks, widths, capped = 0, {}, None
    for f in range(START+1, DIRECT_SUPPORT+1):
        following = {}
        for before, path in active.items():
            for direction in range(4):
                pad = 64 | direction
                args = stairs.wall.horizontal.input_class(pad, False, False)
                motion = stairs.wall.horizontal_move(before.motion, args, before.sides)
                checks += 1
                if before.x+motion[0] >= 979*16:
                    continue
                after = stairs.wall.step(before, pad)
                if f < RELAND and after.x+40*(RELAND-f) < 957*16:
                    continue
                if f == RELAND and not (after.x >= 957*16 and 32 <= after.y <= 36 and after.vy > 0):
                    continue
                if f < DIRECT_SUPPORT and not after.state:
                    continue
                if f == DIRECT_SUPPORT and not (after.state == 0 and after.y == 128
                                               and 916*16 <= after.x < 957*16):
                    continue
                following.setdefault(after, path+bytes((pad,)))
        active = following
        widths[f] = len(active)
        if checks > budget or widths[f] > 200_000:
            capped = f
            break
        if not active:
            break
    if capped is not None or not active:
        return dict(checks=checks, widths=widths, capped_at=capped, supports=None if capped else 0), None
    best = min(active, key=lambda pose: (projected_x(pose), pose.x, active[pose]))
    summary = dict(checks=checks, widths=widths, capped_at=capped, supports=len(active),
                   best_x=best.x/16, best_speed=best.motion[0], best_favorable_x=projected_x(best)/16)
    return summary, (best, active[best])


def check_direct(stock, lead, play):
    support, path = lead
    pads = tuple(map(edge.earlier.mask, path))
    job = carry.job_for(PARENT, START, DIRECT_SUPPORT, (("direct", pads),), ((START, DIRECT_SUPPORT),))
    assert job["limits"]["max_emulated_frames"] <= 8_000
    samples, data = carry.batch("direct", PARENT, job, play)
    assert samples["baseline"] == {f: stock[f] for f in range(START, DIRECT_SUPPORT+1)}
    native = samples["direct"]
    assert stairs.pose(native[DIRECT_SUPPORT]) == support
    assert all(native[f][0x1d] != 0 for f in range(START, DIRECT_SUPPORT))
    assert all(stairs.wall.step(stairs.pose(native[f-1]), native[f][0x6fc]) == stairs.pose(native[f])
               for f in range(START+1, DIRECT_SUPPORT+1))
    assert native[RELAND][0xce] in (32, 33, 34, 35, 36)
    movie = OUT / "direct/candidates/direct.fm2"
    assert data["candidates"][movie.name] == carry.digest(movie)
    source, export = (carry.fm2.read_movie(tape)[3] for tape in (PARENT, movie))
    assert source[:START] == export[:START] and source[DIRECT_SUPPORT:] == export[DIRECT_SUPPORT:]
    assert all(a[::2] == b[::2] for a, b in zip(source, export, strict=True))
    pinned, digest = edge.earlier.original_start(movie, "direct", START, DIRECT_SUPPORT, play)
    assert pinned == native
    saved = movie
    if projected_x(support) < 826.25*16:
        saved = HERE / "candidates" / "direct-7655-support.fm2"
        if play and not saved.exists():
            saved.parent.mkdir(exist_ok=True)
            shutil.copyfile(movie, saved)
        assert carry.digest(movie) == carry.digest(saved)
    return dict(movie=saved.relative_to(ROOT).as_posix(), movie_sha256=carry.digest(movie), trace_sha256=digest,
                native_trace_sha256=data["trace_sha256"], native_advances=data["advances"],
                matched_samples=len(pinned), roof_height=carry.pose(RELAND, pinned[RELAND]),
                right_support=carry.pose(DIRECT_SUPPORT, pinned[DIRECT_SUPPORT]))


def run(play, initial):
    stock, terrain, control = authenticate()
    relands, opening = incoming.incoming_relands(stock)
    computed, candidates = {}, {}
    assert opening["checks"] <= 8_000_000 and max(opening["layers"].values()) <= 220_000
    for date, (_, cutoff) in DATES.items():
        record, witness = edge.cohort(date, relands, stock, terrain)
        computed[date] = record
        if witness and witness[0][0] < cutoff:
            candidates[str(date)] = witness
    physical = None
    if candidates:
        physical = edge.native(stock, candidates, play)
        label = physical["pinned"]["tape"]
        original = OUT / "early-reland/candidates" / f"{label}.fm2"
        saved = HERE / "candidates" / f"early-slow-release-{label}.fm2"
        if play and not saved.exists():
            saved.parent.mkdir(exist_ok=True)
            shutil.copyfile(original, saved)
        assert carry.digest(saved) == physical["pinned"]["movie_sha256"]
        physical["pinned"]["retained"] = saved.name
    direct, lead = direct_descent(stock, 6_000_000 if initial else 8_000_000)
    verified = check_direct(stock, lead, play) if lead else None
    result = dict(control=control, incoming=opening, runoffs=computed, physical=physical,
                  direct=direct | dict(pinned=verified))
    if not initial:
        first = carry.load(OUT / "report-direct-initial.json")
        assert first["control"] == control
        partial = first["direct"]
        assert all(direct["widths"][int(f)] == count for f, count in partial["widths"].items())
        result["initial_direct"] = {key: partial[key] for key in ("checks", "capped_at")}
        result["initial_direct"]["sha256"] = carry.digest(OUT / "report-direct-initial.json")
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--play", action="store_true")
    parser.add_argument("--initial", action="store_true")
    args = parser.parse_args()
    print(json.dumps(run(args.play, args.initial), indent=2))
