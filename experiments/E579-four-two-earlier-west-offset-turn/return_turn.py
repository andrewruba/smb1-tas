#!/usr/bin/env python3
"""Carry the pinned earlier 4-2 roof turn into the World 8 pipe."""

import argparse
from importlib.util import module_from_spec, spec_from_file_location
import json
from pathlib import Path
import shutil


HERE = Path(__file__).resolve().parent
OUT = HERE.parents[1] / "local/experiments/E579"
MOVIE = HERE / "candidates/earlier-offset-support.fm2"
FIRST, SUPPORT, GATE, LAST, PLAYABLE = 7653, 7660, 7710, 7712, 7940

spec = spec_from_file_location("e574_return", HERE.parent /
                              "E574-four-two-west-support-return/west_support.py")
prior = module_from_spec(spec)
spec.loader.exec_module(prior)
carry, direct, stairs, window = prior.carry, prior.direct, prior.stairs, prior.window
prior.OUT, prior.MOVIE = OUT, MOVIE
prior.ordinary.MAX_MOVES, prior.ordinary.MAX_WIDTH = 3_500_000, 170_000


def phases(rows):
    root = stairs.pose(rows[FIRST])
    results = {}
    for holds in range(SUPPORT - FIRST + 1):
        pads, pose = [], root
        for f in range(FIRST + 1, SUPPORT + 1):
            raw = rows[f][0x6fc] & ~2
            if f <= FIRST + holds:
                raw |= 2
            pose = stairs.wall.step(pose, raw)
            measured = stairs.pose(rows[f])
            assert pose.motion[0] == measured.motion[0] == -24
            assert pose._replace(motion=(pose.motion[0], measured.motion[1], *pose.motion[2:])) == measured
            pads.append(raw)
        results[pose.motion[1]] = pose, bytes(pads)
    assert sorted(results) == list(range(8, 256, 32))
    return results


def verify(leader, rows, starts):
    date, gate_x, latch_x, force, _, path = leader
    carry.OUT = OUT
    pads = tuple(map(direct.mask, starts[force][1] + path))
    label = "earlier-offset-return"
    job = carry.job_for(MOVIE, FIRST, LAST, [(label, pads)], ((FIRST, LAST),))
    assert job["limits"]["max_emulated_frames"] <= 8_000
    samples, receipt = carry.batch(label, MOVIE, job, True)
    assert all(samples["baseline"][f] == rows[f] for f in range(FIRST, SUPPORT + 1))
    valid = samples[label]
    assert stairs.pose(valid[SUPPORT]) == starts[force][0]
    for f in range(FIRST + 1, date + 1):
        assert direct.same_room(valid[f-1])
        assert stairs.wall.step(stairs.pose(valid[f-1]), valid[f][0x6fc]) == stairs.pose(valid[f])
    assert (carry.x16(valid[GATE]), carry.x16(valid[date])) == (gate_x, latch_x)
    assert next(f for f, row in valid.items() if row[0xe] == 3) == date
    assert prior.return_path.trim.world_eight(valid[date])
    path_movie = OUT / receipt["batch"] / "candidates" / f"{label}.fm2"
    assert carry.digest(path_movie) == receipt["candidates"][path_movie.name]
    old, new = (carry.fm2.read_movie(movie)[3] for movie in (MOVIE, path_movie))
    assert old[:FIRST] == new[:FIRST] and old[date:] == new[date:]
    assert all(a[::2] == b[::2] for a, b in zip(old, new, strict=True))
    window.OUT, window.FIRST, window.LAST = OUT, FIRST, PLAYABLE
    pinned, sha = window.pin(path_movie, label)
    assert all(pinned[f] == row for f, row in valid.items())
    playable = next(f for f, row in pinned.items() if f > date and row[0xe] == 8
                    and prior.return_path.trim.world_eight(row))
    saved = HERE / "candidates" / f"{label}.fm2"
    shutil.copyfile(path_movie, saved)
    return dict(movie=saved.relative_to(HERE).as_posix(), movie_sha256=carry.digest(saved),
                trace_sha256=sha, native_trace_sha256=receipt["trace_sha256"], matched=len(valid),
                first_left_support=prior.first_left_support(pinned, date), playable_8_1=playable,
                points=[carry.pose(f, pinned[f]) for f in sorted({SUPPORT, GATE, GATE+1, date, playable})])


def run():
    tile, terrain_hash = prior.return_path.terrain()
    rows, sha = carry.pin_samples(MOVIE, OUT / "fceux-earlier-offset-support-minimal")
    proof = carry.load(HERE / "evidence.json")["pinned"]
    assert (carry.digest(MOVIE), sha) == (proof["movie_sha256"], proof["trace_sha256"])
    assert all(direct.same_room(rows[f]) for f in range(FIRST, SUPPORT+1))
    initial = stairs.pose(rows[SUPPORT])
    assert (initial.x, initial.y, initial.motion[:2], initial.state) == (14969, 128, (-24, 8), 0)
    starts = phases(rows)
    physical = prior.verify_phases(rows, starts)
    best, grounded, comparisons = prior.screen(tile, starts)
    return dict(terrain_sha256=terrain_hash, support_trace_sha256=sha, physical_phases=physical,
                comparisons=comparisons, best=prior.describe(best) if best else None,
                grounded=prior.describe(grounded) if grounded else None,
                pinned=verify(grounded if grounded and grounded[:3] == best[:3] else best, rows, starts)
                if best else None)


def boundary():
    label = "earlier-offset-return"
    baseline = HERE / "candidates" / f"{label}.fm2"
    observed, baseline_sha = carry.pin_samples(baseline, OUT / f"fceux-{label}")
    proof = carry.load(HERE / "return-evidence.json")["pinned"]
    assert (carry.digest(baseline), baseline_sha) == (proof["movie_sha256"], proof["trace_sha256"])
    assert (carry.x16(observed[7711]), observed[7711][0x1d]) == (13008, 0)
    assert prior.ordinary.MOUTH + 1 == 13008
    _, body, indices, original = carry.fm2.read_movie(baseline)
    edit = dict(frame=7711, length=1, buttons=direct.mask(direct.DOWN))
    scratch = OUT / "offset-7711-down.fm2"
    scratch.write_bytes(carry.fm2.edited_movie(body, indices, dict(edits=[edit])))
    changed = carry.fm2.read_movie(scratch)[3]
    assert [f for f, (a, b) in enumerate(zip(original, changed, strict=True), 1) if a != b] == [7711]
    assert all(a[::2] == b[::2] for a, b in zip(original, changed, strict=True))
    window.OUT, window.FIRST, window.LAST = OUT, GATE, LAST
    pinned, sha = window.pin(scratch, "offset-7711-down")
    assert pinned[GATE] == observed[GATE]
    assert pinned[7711][0x6fc] == direct.DOWN
    assert next(f for f, row in pinned.items() if row[0xe] == 3) == 7712
    assert prior.return_path.trim.world_eight(pinned[7712])
    return dict(movie_sha256=carry.digest(scratch), trace_sha256=sha, control_trace_sha256=baseline_sha,
                points=[carry.pose(f, ram) for f, ram in pinned.items()])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--boundary", action="store_true")
    print(json.dumps(boundary() if parser.parse_args().boundary else run(), indent=2))
