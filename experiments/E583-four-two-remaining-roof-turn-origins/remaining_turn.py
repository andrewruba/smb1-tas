#!/usr/bin/env python3
"""Compare additional measured cap positions at the stock NES 4-2 roof."""

import argparse
from importlib.util import module_from_spec, spec_from_file_location
import json
from pathlib import Path


HERE = Path(__file__).resolve().parent
EXP = HERE.parent
LOCAL = HERE.parents[1] / "local/experiments"
OUT = LOCAL / "E583"
E579 = EXP / "E579-four-two-earlier-west-offset-turn"
E518 = EXP / "E518-four-two-early-high-pipe-chain"
BASELINE = E518 / "candidates/third-high-pipe-repaired-suffix.fm2"
ROOTS = {
    "restored": ("baseline", 14873, 252),
    "west-one": ("j7411-a9-coast2-ground-0-1", 14872, 248),
    "west-two": ("j7411-a9-coast2-ground-1-1", 14871, 248),
    "west-three": ("j7411-a9-ground-0-2", 14870, 240),
}
DATES = {7630: (7658, 15061), 7631: (7659, 15004), 7632: (7660, 14969), 7633: (7661, 14929)}

spec = spec_from_file_location("packed_turn", E579 / "west_turn.py")
turn = module_from_spec(spec)
spec.loader.exec_module(turn)
carry, earlier, roof, stairs = turn.carry, turn.earlier, turn.roof, turn.stairs
turn.HERE, turn.OUT, turn.DATES, earlier.OUT = HERE, OUT, DATES, OUT
FIRST, END = turn.FIRST, 7661


def authenticate():
    terrain_sha = stairs.setup_terrain()
    receipt = carry.load(turn.ARCHIVE / "run.json")
    archive_sha = carry.digest(turn.ARCHIVE / "trace.csv")
    assert receipt["status"] == "complete"
    assert archive_sha == receipt["outputs_sha256"]["trace.csv"]
    assert receipt["hashes_sha256"]["movie"] == carry.digest(BASELINE)
    names = {label: name for name, (label, _, _) in ROOTS.items()}
    samples = {name: {} for name in ROOTS}
    for label, f, ram in carry.observed(turn.ARCHIVE):
        if label in names and FIRST <= f <= END:
            samples[names[label]][f] = ram

    expected, control_sha = carry.pin_samples(BASELINE, LOCAL / "E518/fceux-repaired-minimal")
    current = carry.load(E518 / "evidence.json")["force_matched_suffix"]
    assert current["trace_sha256"] == control_sha
    assert all(expected[f] == ram for f, ram in samples["restored"].items())
    assert (carry.x16(expected[7659]), expected[7659][0xce], expected[7659][0x57]) == (15004, 128, 232)
    assert expected[7711][0x0e] == 3 and earlier.return_path.trim.world_eight(expected[7711])
    witness = E579 / "candidates/earlier-offset-support.fm2"
    old, old_sha = carry.pin_samples(witness, LOCAL / "E579/fceux-earlier-offset-support-minimal")
    proof = carry.load(E579 / "evidence.json")["pinned"]
    assert (old_sha, carry.digest(witness)) == (proof["trace_sha256"], proof["movie_sha256"])
    assert (carry.x16(old[7660]), old[7660][0xce], old[7660][0x57]) == (14969, 128, 232)
    assert turn.projection(DATES[7632][1], 7660) == turn.projection(DATES[7633][1], 7661)

    source = carry.fm2.read_movie(earlier.SOURCE)[3][:7161]
    parents, controls = {}, {}
    for name, (label, x, force) in ROOTS.items():
        movie = BASELINE if name == "restored" else turn.ARCHIVE / "candidates" / f"{label}.fm2"
        sha = carry.digest(movie)
        if name != "restored":
            assert sha == receipt["candidate_sha256"][movie.name]
        assert carry.fm2.read_movie(movie)[3][:7161] == source
        rows = samples[name]
        assert list(rows) == list(range(FIRST, END + 1))
        first = rows[FIRST]
        assert (carry.x16(first), first[0x705], first[0x57], first[0x416]) == (x, force, 40, 248)
        assert (first[0xce], first[0x1d], first[0x33], first[0x490]) == (32, 0, 1, 255)
        tiles = roof.terrain(first)
        for f, ram in rows.items():
            assert carry.live(ram) and carry.camera(ram) == 770 and ram[0x6d6] == 6
            assert roof.terrain(ram) == tiles
            if f > FIRST:
                assert stairs.wall.step(stairs.pose(rows[f-1]), ram[0x6fc]) == stairs.pose(ram), (name, f)
        parents[name] = movie, rows, tiles
        controls[name] = dict(movie_sha256=sha, ordered_steps=END-FIRST, pose=carry.pose(FIRST, first))
    return parents, dict(native_trace_sha256=archive_sha, terrain_sha256=terrain_sha,
                         e518_trace_sha256=control_sha, e579_trace_sha256=old_sha, roots=controls)


def run(play):
    parents, controls = authenticate()
    reports, candidates = {}, []
    for name, (_, rows, tiles) in parents.items():
        for release, (support, target) in DATES.items():
            expected = rows if (name, release) == ("restored", 7631) else None
            report, leader = turn.compare(rows, release, tiles, expected)
            reports[f"{name}-{release}"] = dict(support_frame=support, target_x=target/16, **report)
            if leader:
                candidates.append((turn.projection(leader[0][0], support), support, name, release, leader))
    pinned = None
    if candidates:
        _, _, name, release, leader = min(candidates)
        movie, rows, _ = parents[name]
        pinned = turn.verify(name, movie, rows, release, leader, play)
    return dict(controls=controls, comparisons=reports, pinned=pinned)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--play", action="store_true")
    OUT.mkdir(parents=True, exist_ok=True)
    print(json.dumps(run(parser.parse_args().play), indent=2))
