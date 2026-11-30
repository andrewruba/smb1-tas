#!/usr/bin/env python3
"""Compare camera placement from measured stock NES gap-123 descents."""

import argparse
from importlib.util import module_from_spec, spec_from_file_location
from itertools import product
import json
from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = ROOT / "local/experiments/E505"
E500 = HERE.parent / "E500-four-two-before-second-strip-reset"
REPLAY = E500 / "candidates/second-strip-gap123-source.fm2"
PARENT = E500 / "candidates/second-strip-gap123.fm2"
GAP, LIMIT = 123, 6_000_000
spec = spec_from_file_location("e505_source_reserve", HERE.parent / "E499-four-two-source-fractional-reserve/reserve.py")
reserve = module_from_spec(spec)
spec.loader.exec_module(reserve)
carry, recovery = reserve.carry, reserve.recovery


def origin_set():
    folder = carry.LOCAL / "E500"
    pinned, fceux_sha = carry.pin_samples(REPLAY, folder / "fceux-wide-source")
    assert carry.digest(REPLAY) == "1f716f9ab506f8fa1a33c874db28b8e31fecde7eac0eadddaba4efdda5c33c95"
    assert fceux_sha == "5eb490d9acacabf928f8641b9e67852a688ae7f4f1d54aa8fcda05377edee9a3"
    resolve, tiles, audit = reserve.check_controls({"cap": pinned})
    native = folder / "wide-tall"
    receipt = carry.load(native / "run.json")
    sha = carry.digest(native / "trace.csv")
    assert sha == receipt["outputs_sha256"]["trace.csv"] == "77c743e6f6e1cfabf48a0d35a24170c3ac7fc06d421e9b759052305476d578f6"
    assert receipt["status"] == "complete" and receipt["counters"]["control_replays"] == 1
    toolchain = carry.load(ROOT / "toolchain.json")
    assert receipt["hashes_sha256"]["rom"] == toolchain["baseline"]["rom_file_sha256"]
    assert receipt["hashes_sha256"]["runner"] == carry.digest(ROOT / toolchain["nesl"]["executable_path"])
    assert receipt["hashes_sha256"]["movie"] == carry.digest(PARENT)
    winner = "n7055-a33-t7097-a20"
    assert receipt["candidate_sha256"][f"{winner}.fm2"] == carry.digest(REPLAY)
    origin = recovery.state(pinned[reserve.FIRST])
    assert origin[:5] == (21222, 1203, 40, 1, 0)
    starting = {origin: winner}
    all_matches, chosen = 0, 0
    for case, f, ram in carry.observed(native):
        if case == winner:
            assert ram == pinned[f]
            all_matches += 1
        if f != reserve.FIRST or case == "baseline" or not carry.live(ram) or ram[0x750:0x752] != bytes((47, 0)):
            continue
        if (carry.x16(ram), carry.camera(ram), ram[0x57], ram[0x45], ram[0x785]) != origin[:5]:
            continue
        assert ram[0x490] == 255 and not ram[0x723] and not ram[0x3A1]
        assert all(recovery.audit.tile(ram, x, y) == tiles[x, y]
                   for x, y in product(range(1312, 1392, 16), reserve.HEIGHTS))
        assert all(not ram[0x0F+i] or 256*ram[0x6E+i]+ram[0x87+i] != 1352 or ram[0x16+i] != 13 for i in range(6))
        starting.setdefault(recovery.state(ram), case)
        chosen += 1
    assert all_matches == len(pinned)
    return starting, resolve, dict(archive_sha256=sha, fceux_sha256=fceux_sha, pinned_matches=all_matches,
                                   movie_sha256=carry.digest(REPLAY), viable_samples=chosen, **audit)


def run(continue_at=None):
    origins, resolve, validated = origin_set()
    first = continue_at or GAP
    limit = {128: 18_000_000, 131: 32_000_000}.get(continue_at, LIMIT)
    results = {}
    for gap in range(first, 133):
        reserve.GAP, reserve.LIMIT = gap, limit
        outcome = reserve.compare(origins, resolve, 0)
        results[gap] = outcome
        if not outcome["complete"] or outcome["terminal_mouth_poses"]:
            break
    assert sum(t["advances"] for t in results.values()) <= limit * (133-first)
    return dict(control=validated, distinct_origins=len(origins), camera_gaps=results)


def compact_report():
    chosen, cutoffs = {}, []
    control = None
    for name in ("report.json", "wider.json", "final.json"):
        stage = carry.load(OUT / name)
        identity = stage["control"], stage["distinct_origins"]
        assert control is None or control == identity
        control = identity
        for gap, raw in stage["camera_gaps"].items():
            details = {k: v for k, v in raw.items() if k not in ("layers", "first_pushes")}
            details["last_full_layer"] = raw["layers"][-1]
            details["first_reset_dates"] = sorted({row["frame"] if isinstance(row, dict) else row[0][0]
                                                   for row in raw["first_pushes"]})
            if not raw["complete"]:
                cutoffs.append(dict(gap=int(gap), advances=raw["advances"], frame=raw["exceeded_on"]))
            chosen[gap] = details
    audit, count = control
    return dict(control=audit, distinct_origins=count, cutoffs=cutoffs, gaps=chosen)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--continue-at", type=int, choices=(128, 131))
    mode.add_argument("--report", action="store_true")
    args = parser.parse_args()
    print(json.dumps(compact_report() if args.report else run(args.continue_at), indent=2))
