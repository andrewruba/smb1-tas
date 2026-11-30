#!/usr/bin/env python3
"""Measure paired and three-row NES controller effects before the E552 pipe landing."""

import argparse
from collections import Counter
from itertools import product
import json
from pathlib import Path
import shutil
import sys

HERE = Path(__file__).resolve().parent
EXP = HERE.parent
ROOT = EXP.parent
OUT = ROOT / "local/experiments/E555"
E552 = EXP / "E552-four-two-gap133-vine-source"
BASE = "gap133-intended-source.fm2"
LAST = 7167
PADS = ("........", "R.......", ".L......", "RL......", "......B.", "R.....B.", ".L....B.", "RL....B.")

sys.path.insert(0, str(E552))
import source
from source import brake, carry, observe, terminal_floor
from audit import tile

TILES = tuple(product(range(1312, 1376, 16), range(144, 209, 16)))


def foreground(ram):
    return tuple(tile(ram, x, y) for x, y in TILES)


def clear(ram):
    return all(not 1300 <= x <= 1375 for _, x, _ in source.actors(ram))


def validate_archive(folder, movie):
    receipt = carry.load(folder / "run.json")
    toolchain = carry.load(ROOT / "toolchain.json")
    assert receipt["status"] == "complete" and receipt["counters"]["control_replays"] == 1
    digests = receipt["hashes_sha256"]
    assert digests["movie"] == carry.digest(movie) and digests["rom"] == toolchain["baseline"]["rom_file_sha256"]
    assert digests["runner"] == carry.digest(ROOT / toolchain["nesl"]["executable_path"])
    assert receipt["outputs_sha256"]["trace.csv"] == carry.digest(folder / "trace.csv")
    return receipt


def controls():
    evidence = carry.load(E552 / "evidence.json")
    folder = OUT.parent / "E552"
    e552_entry = evidence["entry"]["pinned"]
    retained = E552 / "candidates" / BASE
    normal, trace_sha = carry.pin_samples(retained, folder / e552_entry["archive"])
    early_evidence = e552_entry["earlier_down"]
    early_movie = folder / "gap133-early-down-7167.fm2"
    early, early_sha = carry.pin_samples(early_movie, folder / early_evidence["archive"])
    for movie, sha, earlier in ((retained, trace_sha, e552_entry), (early_movie, early_sha, early_evidence)):
        assert (carry.digest(movie), sha) == (earlier["movie_sha256"], earlier["trace_sha256"])
    assert all(normal[f] == early[f] for f in range(min(normal), LAST))
    assert (carry.x16(early[LAST-1]), carry.x16(early[LAST]), early[LAST][0x57], early[LAST][0x6ff]) == (
        21552, 21568, 16, 1)
    assert (early[LAST][0x0e], early[LAST][0x750:0x752]) == (3, bytes((47, 0)))
    assert early[7170][0x750:0x752] == bytes((66, 8))
    assert normal[7168][0x0e] == 3 and normal[7168][0x6ff] == 0
    assert all(clear(normal[f]) and foreground(normal[f]) == foreground(normal[7158]) for f in range(7158, 7169))
    assert [tile(normal[7158], x, 160) for x in (1312, 1328, 1344, 1360)] == [0, 0, 16, 17]
    assert all(carry.digest(source.GAME_DIR / p) == sha for p, sha in source.GAME_SOURCE.items())
    track = folder / "tall"
    receipt = validate_archive(track, source.MOVIE)
    assert receipt["outputs_sha256"]["trace.csv"] == evidence["tall"]["receipt"]["trace_sha256"]
    leaders = evidence["tall"]["leaders"]
    selected = {name: {} for name, _ in leaders}
    for label, f, ram in carry.observed(track):
        if label in selected:
            selected[label][f] = ram
    anchors, control_records, old_keys = [], [], set()
    for index, (name, first) in enumerate(leaders, 1):
        assert first in (7158, 7159)
        movie = track / "candidates" / f"{name}.fm2"
        assert carry.digest(movie) == receipt["candidate_sha256"][movie.name]
        prior = folder / f"source-prep{index}"
        old = validate_archive(prior, movie)
        assert old["outputs_sha256"]["trace.csv"] == evidence["entry"]["prep"][index-1]["trace_sha256"]
        tape = selected[name]
        prior_roots = {}
        for label, f, ram in carry.observed(prior):
            if label == "baseline":
                assert tape[f] == ram
            if f < 7164 and terminal_floor(ram):
                prior_roots.setdefault(label, (f, carry.x16(ram), brake.movement(ram)))
        old_keys.update(prior_roots.values())
        assert terminal_floor(tape[first])
        anchors.append((name, first, movie, tape))
        control_records.append(dict(case=name, movie_sha256=carry.digest(movie), footage=observe(first, tape[first])))
    record = dict(e552_correct_trace=trace_sha, e552_early_trace=early_sha,
                  e552_exact_early=observe(LAST, early[LAST]), e552_tall_controls=control_records)
    assert len(old_keys) == evidence["entry"]["distinct_starts"]
    return anchors, record, old_keys


def trial(index, anchor, play):
    name, first, movie, native = anchor
    start, end = first-3, first+4
    plans = [("p" + "".join(map(str, ids)), tuple(PADS[i] for i in ids) + (carry.RIGHT,)*4)
             for ids in product(range(len(PADS)), repeat=3)]
    label = f"landing-{index}"
    carry.OUT = OUT
    cfg = carry.job_for(movie, start, end, plans, ((start, end),))
    assert cfg["limits"]["max_emulated_frames"] <= 11000
    tapes, receipt = carry.batch(label, movie, cfg, play)
    original = {f: native[f] for f in range(start, end+1)}
    assert tapes.pop("baseline") == original == tapes["p555"]
    seeds, stats, first_foot = {}, Counter(), Counter()
    original_position = carry.x16(original[first])
    for case, tape in tapes.items():
        assert tape[start] == original[start]
        grounded = next((f for f in range(start+1, end-1) if terminal_floor(tape[f])), None)
        if grounded is None or not all(terminal_floor(tape[f]) for f in range(grounded, grounded+3)):
            stats["no_sustained_gap133"] += 1
            continue
        for f in range(grounded+1, grounded+3):
            old, new = tape[f-1], tape[f]
            result = brake.step(brake.movement(old), *brake.input_class(new[0x6fc], True, True))
            assert result == brake.movement(new)
            assert carry.x16(new) == carry.x16(old) + result[0]
            assert carry.camera(new) == carry.x16(new)//16 - 133
        ram = tape[grounded]
        assert clear(ram) and foreground(ram) == foreground(original[first])
        key = grounded, carry.x16(ram), brake.movement(ram)
        phase_cost = original_position+40*(grounded-first)-carry.x16(ram)
        stats["no_pace_cost" if phase_cost == 0 else "fraction_spent"] += 1
        first_foot[grounded] += 1
        seeds.setdefault(key, (index, case, tape, receipt))
    result = dict(parent=name, observations=dict(stats), first_foot=dict(sorted(first_foot.items())),
                  distinct_starts=len(seeds), receipt=source.trimmed(receipt))
    return seeds, result


def compare(seeds, allowance):
    brake.DEADLINE, brake.MAX_EXTRA = LAST, allowance
    brake.pace_possible.cache_clear()
    checks, leaders, deficit = 0, [], []
    for key, recipe in seeds.items():
        f, _, _ = key
        index, name, tape, _ = recipe
        brake.BRANCH = f
        result = brake.scan(tape)
        checks += result["evaluations"]
        assert checks <= 2_000_000
        last = result["deadlines"][-1]
        extra = last["extra_pixels"]
        if extra is not None:
            deficit.append((int(16*extra), index, name, key))
        if result["leaders"]:
            leaders.extend((candidate["frame"], -candidate["x"], index, name, key, candidate)
                           for candidate in result["leaders"])
    nearest = min(deficit, default=None)
    return sorted(leaders), dict(checks=checks, actual_entry_recipes=len(leaders),
                                 minimal_granted_x16=nearest[0] if nearest else None,
                                 nearest=dict(root=nearest[3], batch=nearest[1], case=nearest[2]) if nearest else None)


def pin(candidate, seeds, play):
    date, _, index, name, key, recipe = candidate
    _, _, tape, receipt = seeds[key]
    first = key[0]
    original = OUT / receipt["batch"] / "candidates" / f"{name}.fm2"
    assert carry.digest(original) == receipt["candidates"][original.name]
    edits = enumerate(recipe["pads"], first+1)
    compiled = source.write_movie(original, edits, OUT / f"gap133-entry-{date}.fm2")
    source.OUT = OUT
    observed, proof = source.pin(compiled, f"gap133-entry-{date}", first, 7248, play)
    assert observed[first] == tape[first]
    landed = observed[date]
    assert (landed[0x0e], landed[0x6ff], carry.x16(landed)/16, carry.camera(landed)) == (
        3, 0, recipe["x"], recipe["camera"])
    for f in range(date, date+49):
        ram = observed[f]
        assert ram[0x750:0x752] == bytes((47, 0)) and carry.camera(ram) == recipe["camera"]
    room = next(f for f, ram in observed.items()
                if f > date and carry.live(ram) and carry.camera(ram) == 0 and ram[0x750:0x752] == bytes((47, 0)))
    target = HERE / "candidates" / compiled.name
    if play and not target.exists():
        target.parent.mkdir(exist_ok=True)
        shutil.copyfile(compiled, target)
    assert carry.digest(target) == proof["movie_sha256"]
    return dict(case=name, batch=index, movie=target.relative_to(HERE).as_posix(),
                latch=observe(date, landed), room=observe(room, observed[room]), **proof)


def run(play, pin_entry):
    anchors, proof, old_keys = controls()
    seeds, info = {}, []
    for index, anchor in enumerate(anchors, 1):
        roots, summary = trial(index, anchor, play)
        seeds.update({key: value for key, value in roots.items() if key not in seeds})
        info.append(summary)
    assert old_keys <= seeds.keys()
    entries, exact = compare(seeds, 0)
    diagnostic = None
    if not entries:
        _, diagnostic = compare(seeds, 32)
        assert exact["checks"] + diagnostic["checks"] <= 2_000_000
    pinned = pin(entries[0], seeds, play) if entries and pin_entry else None
    return dict(controls=proof, native=info, e552_single_roots=len(old_keys),
                distinct_ground_roots=len(seeds), exact=exact, diagnostic=diagnostic, pinned=pinned)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--play", action="store_true")
    parser.add_argument("--pin", action="store_true", help="Verify any earlier actual 47/0 entry.")
    args = parser.parse_args()
    print(json.dumps(run(args.play, args.pin), indent=2))
