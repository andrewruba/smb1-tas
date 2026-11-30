#!/usr/bin/env python3
"""Check the ordinary shelf carry from the recorded early 4-2 gap starts."""

import argparse
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor
from itertools import product
import json
from pathlib import Path
import sys


ROOT = Path(__file__).resolve().parents[2]
PREVIOUS = ROOT / "experiments/E344-four-two-isolated-brick-hold"
ARCHIVE = ROOT / "local/experiments/E344"
OUT = ROOT / "local/experiments/E363"
sys.path.insert(0, str(ROOT / "experiments/E349-four-two-open-shelf-carry"))
import continuous as model


shelf, carry = model.shelf, model.shelf.carry
WIDTH, ADVANCES = 450_000, 12_000_000
SOLID = {0, 0x52, 0x54, 0x5A}


def terrain(ram):
    return {
        (x, y): ram[(0x500 if x // 16 % 32 < 16 else 0x5D0) + x // 16 % 16 + y - 32]
        for x, y in product(range(416, 593, 16), range(64, 209, 16))
    }


def measure(frame, movie, trace, samples):
    ram = samples[frame]
    root = shelf.observed(ram)
    actual_tiles = terrain(ram)
    modeled_tiles = {cell: tile for cell, tile in actual_tiles.items() if tile in SOLID}
    previous, checked = root, 0
    limit = None
    for date in range(frame + 1, max(samples) + 1):
        raw = samples[date]
        assert carry.live(raw) and not any(raw[0x0F:0x15])
        later_tiles = terrain(raw)
        if any(later_tiles[cell] != block for cell, block in modeled_tiles.items()):
            limit = dict(frame=date, reason="terrain changes")
            break
        try:
            upcoming = model.move(modeled_tiles, previous, raw[0x6FC])
        except model.TerrainChange:
            limit = dict(frame=date, reason="mutable head contact")
            break
        except KeyError as missed:
            cell = missed.args[0]
            limit = dict(frame=date, reason="unsupported tile", cell=list(cell), tile=actual_tiles.get(cell))
            break
        actual = shelf.observed(raw)
        assert upcoming == actual, (movie, date, upcoming, actual)
        previous, checked = actual, checked + 1
    proof = dict(movie=str(movie.relative_to(ROOT)), movie_sha256=carry.digest(movie),
                 trace_sha256=trace, control_moves=checked, control_stop=limit,
                 unsupported_tiles=sum(tile not in SOLID for tile in actual_tiles.values()),
                 root=carry.pose(frame, ram))
    return (frame, root, modeled_tiles), proof


def starting_states():
    movie = PREVIOUS / "candidates/upper-gap-contact.fm2"
    rows, trace = carry.pin_samples(movie, ARCHIVE / "pinned-gap")
    roots = {"pinned-east-foot": measure(6788, movie, trace, rows)}
    assert roots["pinned-east-foot"][1]["root"]["x"] == 469.125
    expected = carry.load(ARCHIVE / "gap-report.json")
    toolchain = carry.load(ROOT / "toolchain.json")
    assert expected["witnesses"]["east-deep-foot"]["sha256"] == carry.digest(movie)
    selected = {}
    for archived in expected["batches"]:
        folder = ARCHIVE / archived["batch"]
        run = carry.load(folder / "run.json")
        trace_hash = carry.digest(folder / "trace.csv")
        assert run["status"] == "complete"
        assert run["hashes_sha256"]["rom"] == toolchain["baseline"]["rom_file_sha256"]
        assert trace_hash == run["outputs_sha256"]["trace.csv"] == archived["trace_sha256"]
        assert run["counters"]["control_replays"] == 1
        samples = defaultdict(dict)
        for identity, date, ram in carry.observed(folder):
            samples[identity][date] = ram
        for identity, history in samples.items():
            if identity == "baseline":
                continue
            for date in (6788, 6789, 6790):
                ram = history[date]
                state = shelf.observed(ram)
                if state.state == 0 and state.y == 128 and state.x >= 468 * 16 and state.timer:
                    candidate = folder / "candidates" / f"{identity}.fm2"
                    assert run["candidate_sha256"][candidate.name] == carry.digest(candidate)
                    selected.setdefault((date, state), (candidate, trace_hash, history))
                    break

    assert 1 <= len(selected) <= expected["counts"]["earlier-deep-floor"] == 3
    for index, ((date, state), (candidate, trace_hash, history)) in enumerate(selected.items(), 1):
        job, proof = measure(date, candidate, trace_hash, history)
        assert job[1] == state
        assert job[2] == roots["pinned-east-foot"][0][2]
        roots[f"early-floor-{index}"] = job, proof
    return roots


def compare(label, job):
    model.BRANCH, state, tiles = job
    model.WIDTH = WIDTH
    return model.compare(label, state, tiles, limit=ADVANCES, joint=True)


def compact(validation, searched):
    report = {}
    for label, raw in searched.items():
        layers = raw["layers"]
        report[label] = {key: value for key, value in raw.items() if key != "layers"}
        report[label].update(last_layer=layers[-1], peak=max(layer["states"] for layer in layers))
    return dict(controls=validation, results=report)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("check", "screen", "report"))
    args = parser.parse_args()
    roots = starting_states()
    validation = {label: proof for label, (_, proof) in roots.items()}
    if args.stage == "check":
        print(json.dumps(validation, indent=2))
        return
    if args.stage == "report":
        existing = carry.load(OUT / "screen.json")
        assert existing["controls"] == validation
        print(json.dumps(compact(validation, existing["results"]), indent=2))
        return
    with ProcessPoolExecutor(max_workers=2) as pool:
        pending = {label: pool.submit(compare, label, job) for label, (job, _) in roots.items()}
        results = {label: future.result() for label, future in pending.items()}
    print(json.dumps(dict(controls=validation, results=results), indent=2))


if __name__ == "__main__":
    main()
