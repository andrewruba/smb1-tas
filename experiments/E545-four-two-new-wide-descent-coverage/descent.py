#!/usr/bin/env python3
"""Compare actual new wide-vine origins in the stock NES source corridor."""

from collections import Counter
import json
from pathlib import Path
import sys


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
EXP = HERE.parent
FIRST, END = 7146, 7160
E540 = EXP / "E540-four-two-wide-shore-vine-carry"
E541 = EXP / "E541-four-two-wide-last-held-facing"
E542 = EXP / "E542-four-two-wide-brick-release"
BATCHES = ("direct", "rehop", "brick-step", "brick-run-brake")

sys.path.insert(0, str(EXP / "E450-four-two-plant-free-source-camera-hold"))
from contact import carry, foot_reach, recovery


def controls():
    old = carry.load(E540 / "evidence.json")["far"]["pinned"]
    original, old_sha = carry.pin_samples(E540 / old["movie"], carry.LOCAL / "E540/fceux-wide-source")
    assert (carry.digest(E540 / old["movie"]), old_sha) == (old["movie_sha256"], old["trace_sha256"])
    new = carry.load(E541 / "evidence.json")["pinned"]
    paced, new_sha = carry.pin_samples(E541 / new["movie"], carry.LOCAL / "E541/fceux-wide-held-carry-offscreen")
    assert (carry.digest(E541 / new["movie"]), new_sha) == (new["movie_sha256"], new["trace_sha256"])
    assert carry.x16(paced[FIRST]) - carry.x16(original[FIRST]) == 10
    tiles = recovery.terrain(original[FIRST])
    assert all(recovery.terrain(paced[f]) == tiles for f in range(FIRST, END+1))
    resolve = recovery.collision_model(tiles)
    assert all(recovery.check_pair(paced[f-1], paced[f], resolve)[0] == 0 for f in range(FIRST+1, END+1))
    assert all(carry.digest(recovery.audit.GAME_DIR / p) == d for p, d in recovery.audit.GAME_SOURCE.items())
    return original, paced, tiles, resolve, dict(e540_trace=old_sha, e541_trace=new_sha,
                                                e541_matched=END-FIRST)


def actors(ram):
    return [(i, ram[0x16+i], ram[0x6e+i]*256+ram[0x87+i]) for i in range(6) if ram[0x0f+i]]


def eligible(row):
    x, camera = carry.x16(row), carry.camera(row)
    return (carry.live(row) and row[0x57] == 40 and row[0x490] == 255 and not row[0x785]
            and not row[0x723] and not row[0x3a1] and row[0x750:0x752] == bytes((47, 0))
            and x//16-camera == 131 and x+40*(END-FIRST) >= recovery.MOUTH
            and all(not 1300 <= at <= 1400 for _, _, at in actors(row)))


def archives(original, tiles):
    parent = carry.digest(E540 / carry.load(E540 / "evidence.json")["far"]["pinned"]["movie"])
    toolchain = carry.load(ROOT / "toolchain.json")
    report, roots, ends = {}, {}, {}
    for batch in BATCHES:
        folder = carry.LOCAL / "E542" / batch
        receipt = carry.load(folder / "run.json")
        sha = carry.digest(folder / "trace.csv")
        assert receipt["status"] == "complete" and receipt["counters"]["control_replays"] == 1
        assert sha == receipt["outputs_sha256"]["trace.csv"]
        assert receipt["hashes_sha256"]["movie"] == parent
        assert receipt["hashes_sha256"]["rom"] == toolchain["baseline"]["rom_file_sha256"]
        assert receipt["hashes_sha256"]["runner"] == carry.digest(ROOT / toolchain["nesl"]["executable_path"])
        count, admitted = 0, 0
        for name, f, ram in carry.observed(folder):
            if name == "baseline":
                assert original[f] == ram
            if f != FIRST or name == "baseline":
                continue
            count += 1
            label = f"{batch}/{name}"
            ends[label] = ram
            if not eligible(ram) or recovery.state(ram) == recovery.state(original[FIRST]):
                continue
            assert recovery.terrain(ram) == tiles
            admitted += 1
            roots.setdefault(recovery.state(ram), label)
        assert count == len(receipt["config"]["trials"])
        report[batch] = dict(native=count, checked_roots=admitted, trace_sha256=sha)
    return roots, ends, report


def pin_matches(ends):
    evidence = carry.load(E542 / "evidence.json")
    matched = {}
    for row in evidence["pinned"]:
        movie = ROOT / row["movie"]
        folder = carry.LOCAL / "E542" / row.get("archive", f"fceux-{movie.stem}")
        pinned, sha = carry.pin_samples(movie, folder)
        assert (carry.digest(movie), sha) == (row["movie_sha256"], row["fceux_trace_sha256"])
        known = [ram for label, ram in ends.items() if label.endswith("/" + movie.stem)]
        assert len(known) == 1 and pinned[FIRST] == known[0]
        matched[movie.stem] = sha
    return matched


def compare(roots, resolve):
    recovery.FIRST, recovery.LAST, recovery.MAX_ADVANCES = FIRST, END, 18_000_000
    recovery.future_reach = foot_reach
    return recovery.screen(roots, resolve)


def run():
    original, leader, tiles, resolve, proof = controls()
    assert eligible(leader[FIRST])
    roots, ends, receipts = archives(original, tiles)
    roots[recovery.state(leader[FIRST])] = "E541"
    report = compare(roots, resolve)
    return dict(controls=proof | {"e542_original_start": pin_matches(ends)}, archives=receipts,
                roots=[dict(case=name, pose=state) for state, name in roots.items()],
                initial_y=dict(sorted(Counter(state[-1][0] for state in roots).items())), result=report)


if __name__ == "__main__":
    print(json.dumps(run(), indent=2))
