#!/usr/bin/env python3
"""Compare controller-derived return phases from a recovered stock NES support."""

import argparse
import importlib.util
import json
from pathlib import Path
import shutil

HERE = Path(__file__).resolve().parent
EXP = HERE.parent
ROOT = HERE.parents[1]
LOCAL = ROOT / "local/experiments"
OUT = LOCAL / "E556"
PARENT = EXP / "E162-four-two-roof-landing-phase/candidates/clear-drop.fm2"
ARCHIVE = LOCAL / "E162/fceux-drop-001"
BRANCH, SUPPORT, DEADLINE, END, PLAYABLE_END = 7653, 7660, 7710, 7713, 7940
STOCK_FORCE = 128

spec = importlib.util.spec_from_file_location("middle_return", EXP / "E554-four-two-7656-pipe-return/return_from_support.py")
prior = importlib.util.module_from_spec(spec)
spec.loader.exec_module(prior)
carry, direct, return_path, stairs, window = prior.carry, prior.direct, prior.return_path, prior.stairs, prior.window
carry.OUT = OUT
prior.FIRST = SUPPORT
prior.STEER_END = 7671
prior.LAUNCH_END = 7672
prior.LAST = END
prior.MAX_MOVES = 2_000_000
prior.MAX_WIDTH = 120_000


def authenticate():
    tile, terrain = return_path.terrain()
    control, digest = carry.pin_samples(PARENT, ARCHIVE)
    assert carry.fm2.read_movie(PARENT)[3][:7161] == carry.fm2.read_movie(direct.SOURCE)[3][:7161]
    support = stairs.pose(control[SUPPORT])
    assert (support.x, support.y, support.motion[:2], support.state) == (14980, 128, (-24, STOCK_FORCE), 0)
    for f in range(BRANCH+1, SUPPORT+1):
        assert control[f][0x6fc] == 2 and direct.same_room(control[f-1]) and direct.same_room(control[f])
        assert carry.x16(control[f]) == carry.x16(control[f-1])-24
        predicted = stairs.wall.step(stairs.pose(control[f-1]), 2)
        assert predicted == stairs.pose(control[f])
        assert (predicted.motion[1]-stairs.pose(control[f-1]).motion[1]) % 256 == 96
    incumbent = EXP / "E518-four-two-early-high-pipe-chain/candidates/third-high-pipe-repaired-suffix.fm2"
    incumbent_rows, incumbent_hash = carry.pin_samples(incumbent, LOCAL / "E518/fceux-repaired-minimal")
    assert (incumbent_rows[7710][0x0e], incumbent_rows[7711][0x0e]) == (8, 3)
    assert return_path.trim.world_eight(incumbent_rows[7711])
    return control, tile, dict(movie_sha256=carry.digest(PARENT), source_trace_sha256=digest,
                               terrain_sha256=terrain, cap_updates=SUPPORT-BRANCH,
                               cap_start=carry.pose(BRANCH, control[BRANCH]),
                               support=carry.pose(SUPPORT, control[SUPPORT]),
                               incumbent_trace_sha256=incumbent_hash,
                               incumbent_7710=carry.x16(incumbent_rows[7710])/16)


def phases(control):
    result = {}
    for coasts in range(8):
        earlier = [2] * (SUPPORT-BRANCH-coasts) + [0] * coasts
        current = stairs.pose(control[BRANCH])
        for f, pad in enumerate(earlier, BRANCH+1):
            current = stairs.wall.step(current, pad)
            reference = stairs.pose(control[f])
            assert current._replace(motion=(current.motion[0], reference.motion[1], *current.motion[2:])) == reference
        result[current.motion[1]] = (current, bytes(earlier))
    assert list(result) == [128, 32, 192, 96, 0, 160, 64, 224]
    return result


def matching_return(standing, path, tile):
    ground = standing
    gate_x = None
    for f, pad in enumerate(path, SUPPORT+1):
        ground = stairs.wall.step(ground, pad)
        if ground.sides != 3 or ground.y > 192:
            return None
        if f == DEADLINE:
            gate_x = ground.x
    if not path[-1] & 4 or not return_path.mouth(ground, tile):
        return None
    return dict(latch=SUPPORT+len(path), x_at_latch=ground.x/16, gate_x=gate_x/16)


def choose(roots, tile):
    stages, best_paths = {}, {}
    for force, (standing, _) in roots.items():
        planner = prior.Search(standing, tile)
        results = planner.run()
        selected = []
        for route, (_, _, path) in planner.best.items():
            score = matching_return(standing, path, tile)
            assert score is not None
            selected.append((score["latch"], score["gate_x"], score["x_at_latch"], route, path))
        if selected and results["limit"] is None:
            best_paths[force] = min(selected)
        stages[force] = results
    if not best_paths:
        return stages, {}, None
    winner = min(best_paths, key=lambda force: (best_paths[force], force != STOCK_FORCE, force))
    prefix = best_paths[winner][-1]
    outcomes = {f"force-{winner}": (winner, prefix)}
    compare = None
    if winner != STOCK_FORCE:
        same = matching_return(roots[STOCK_FORCE][0], prefix, tile)
        if same:
            outcomes["stock-force"] = (STOCK_FORCE, prefix)
            compare = "matched inputs after support"
        elif STOCK_FORCE in best_paths:
            outcomes["stock-force"] = (STOCK_FORCE, best_paths[STOCK_FORCE][-1])
            compare = "best verified return from original force"
    return stages, outcomes, compare


def native(control, roots, selected, tile, play):
    named = [(label, tuple(map(direct.mask, roots[force][1]+tail)))
             for label, (force, tail) in selected.items()]
    job = carry.job_for(PARENT, BRANCH, END, named, ((BRANCH, END),))
    assert len(job["trials"]) <= 2 and job["limits"]["max_emulated_frames"] <= 8000
    samples, receipt = carry.batch("return-phases", PARENT, job, play)
    restored = samples.pop("baseline")
    assert all(control[f] == restored[f] for f in range(BRANCH, max(control)+1))
    assert restored[SUPPORT] == control[SUPPORT]
    original = carry.fm2.read_movie(PARENT)[3]
    settled = {}
    for label, (force, tail) in selected.items():
        data = samples[label]
        movie = OUT / "return-phases" / "candidates" / f"{label}.fm2"
        assert receipt["candidates"][movie.name] == carry.digest(movie)
        edited = carry.fm2.read_movie(movie)[3]
        date = SUPPORT+len(tail)
        assert edited[:BRANCH] == original[:BRANCH] and edited[date:] == original[date:]
        assert all(a[0] == b[0] and a[2] == b[2] for a, b in zip(original, edited, strict=True))
        assert stairs.pose(data[SUPPORT]) == roots[force][0]
        assert all(direct.same_room(data[f]) for f in range(BRANCH, date))
        for f in range(BRANCH+1, date+1):
            assert stairs.wall.step(stairs.pose(data[f-1]), data[f][0x6fc]) == stairs.pose(data[f])
        assert next(f for f, raw in data.items() if raw[0x0e] == 3) == date
        assert return_path.trim.world_eight(data[date])
        window.OUT, window.FIRST, window.LAST = OUT, BRANCH, PLAYABLE_END
        pinned, digest = window.pin(movie, f"return-{label}")
        assert all(pinned[f] == raw for f, raw in data.items())
        ready = next(f for f in range(date+1, PLAYABLE_END+1)
                     if pinned[f][0x0e] == 8 and return_path.trim.world_eight(pinned[f]))
        expected = matching_return(roots[force][0], tail, tile)
        assert (expected["gate_x"], expected["x_at_latch"]) == (carry.x16(pinned[DEADLINE])/16, carry.x16(pinned[date])/16)
        settled[label] = dict(force=force, coasts=roots[force][1].count(0),
                              matched_samples=len(data), trace_sha256=digest, movie_sha256=carry.digest(movie),
                              actual_7710=carry.pose(DEADLINE, pinned[DEADLINE]),
                              world_eight=carry.pose(date, pinned[date]), playable_8_1=ready)
    primary = next(iter(selected))
    saved = HERE / "candidates" / "zero-fall-return.fm2"
    if play and not saved.exists():
        saved.parent.mkdir(exist_ok=True)
        shutil.copyfile(OUT / "return-phases" / "candidates" / f"{primary}.fm2", saved)
    assert carry.digest(saved) == settled[primary]["movie_sha256"]
    return dict(native_trace_sha256=receipt["trace_sha256"], native_advances=receipt["advances"],
                movies=settled, retained=saved.name)


def summarize(model):
    widths = model["widths"]
    return {key: value for key, value in model.items() if key not in ("widths", "leaders")} | dict(
        peak_states=max((ground+air for _, ground, air in widths), default=0),
        last_frame=widths[-1][0] if widths else SUPPORT,
        leaders={route: {key: value for key, value in entry.items() if key != "masks"}
                 for route, entry in model["leaders"].items()})


def run(play, initial):
    pinned, tile, controls = authenticate()
    roots = phases(pinned)
    if not initial:
        prior.LAST = 7712
        prior.MAX_MOVES = 2_500_000
        prior.MAX_WIDTH = 150_000
    report, selected, pairing = choose(roots, tile)
    actual = native(pinned, roots, selected, tile, play) if selected else None
    result = dict(controls=controls, phases={f: dict(coasts=inputs.count(0),
                                                   model=report[f] if initial else summarize(report[f]))
                                           for f, (_, inputs) in roots.items()},
                  comparison=pairing, physical=actual)
    if not initial:
        old = carry.load(OUT / "report.json")
        assert old["controls"] == controls and old["physical"] is None
        result["initial_limits"] = {
            f: {key: entry["model"][key] for key in ("moves", "limit", "unfinished")}
            for f, entry in old["phases"].items()
        }
        result["initial_receipt_sha256"] = carry.digest(OUT / "report.json")
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--play", action="store_true")
    parser.add_argument("--initial", action="store_true")
    args = parser.parse_args()
    print(json.dumps(run(args.play, args.initial), indent=2))
