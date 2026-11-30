#!/usr/bin/env python3
"""Compare late dry falls from two measured stock NES 4-2 roof poses."""

from importlib.util import module_from_spec, spec_from_file_location
import json
from pathlib import Path
import shutil
import sys


HERE = Path(__file__).resolve().parent
E573 = HERE.parent / "E573-four-two-roof-phase-offset-composition"
OUT = HERE.parents[1] / "local/experiments/E575"
FIRST, DEADLINE = 7627, 7710
COHORTS = {7632: (7661, 14974), 7633: (7662, 14933)}
MOVES, WIDTH = 3_000_000, 150_000

spec = spec_from_file_location("low_roof", E573 / "compose.py")
low_roof = module_from_spec(spec)
spec.loader.exec_module(low_roof)
carry, earlier, corner, roof, stairs = (
    low_roof.carry, low_roof.earlier, low_roof.corner, low_roof.roof, low_roof.stairs
)


def authenticate():
    control, _, low, proof = low_roof.authenticate()
    tapes, recorded, _, native = low_roof.experiments(control, low, False)
    witness = E573 / "candidates/low-phase-side-coast.fm2"
    branch, trace_hash = carry.pin_samples(witness, OUT.parent / "E573/fceux-best-side-minimal")
    assert (carry.x16(branch[7661]), carry.signed(branch[7661][0x57])) == (14974, -24)
    assert all(stairs.wall.step(stairs.pose(branch[f-1]), ram[0x6fc]) == stairs.pose(ram)
               for f, ram in branch.items() if f > 7641)
    composed = OUT.parent / "E573/composition/candidates"
    for label in ("slow-cap", "slow-west"):
        movie = composed / f"{label}.fm2"
        assert carry.digest(movie) == recorded[label]["movie_sha256"]
        assert carry.fm2.read_movie(movie)[3][:7161] == carry.fm2.read_movie(earlier.SOURCE)[3][:7161]
        for f in range(FIRST + 1, 7662):
            assert stairs.wall.step(stairs.pose(tapes[label][f-1]), tapes[label][f][0x6fc]) == stairs.pose(tapes[label][f])
    assert carry.fm2.read_movie(witness)[3][:7641] == carry.fm2.read_movie(composed / "slow-west.fm2")[3][:7641]
    cap_date = next(f for f, ram in branch.items() if carry.signed(ram[0x57]) == -24)
    return composed, tapes, branch, dict(native_trace_sha256=native["trace_sha256"],
                                         pinned_trace_sha256=trace_hash, terrain_sha256=proof["terrain_sha256"],
                                         witness_sha256=carry.digest(witness), witness_cap_date=cap_date,
                                         witness_points=[carry.pose(f, branch[f]) for f in (7641, 7642, cap_date, 7661)],
                                         roots={label: carry.pose(FIRST, tapes[label][FIRST])
                                                for label in ("slow-cap", "slow-west")})


def compare(rows, release, exact_control):
    at, target = COHORTS[release]
    start = corner.pose(rows[FIRST])
    x, motion, state, *vertical, sides = start
    assert (state, sides, vertical) == (0, 255, [32, 0, 0, 40])
    tiles = roof.terrain(rows[FIRST])
    speeds = earlier.speed_grant()
    gates = earlier.reverse_ground(x, release, at, target, speeds)
    active = {(x, motion): b""} if (gates[FIRST].get(motion[0], 0) >> x) & 1 else {}
    widths, moves, cutoff = {}, 0, None
    # The inherited row only orders the four air masks. Every direction is tried.
    ordered = rows | {7662: rows[7661]}
    for f in range(FIRST + 1, at + 1):
        if f <= release:
            active, steps = earlier.grounded(active, f, release, gates[f], ordered, speeds, vertical)
        else:
            active, steps = earlier.falling(active, f, at, target, ordered, tiles)
        widths[f] = len(active)
        moves += steps
        if moves > MOVES or len(active) > WIDTH:
            cutoff = f
            break
        if not active:
            break
    if cutoff is None and exact_control is not None:
        assert exact_control in active
    leader = None
    if cutoff is None:
        leader = min(active, key=lambda group: (group[0], group[1][1], active[group]), default=None)
    report = dict(support_frame=at, target_x=target/16, moves=moves, widths=widths, cutoff=cutoff,
                  support_count=len(active) if cutoff is None else None,
                  best_x=leader[0]/16 if leader else None,
                  forces_at_best=sorted({s[1][1] for s in active if s[0] == leader[0]}) if leader else [],
                  matched_control=exact_control in active if exact_control is not None and cutoff is None else None)
    return report, (leader, active[leader]) if leader else None


def projection(x, support):
    return x - sum(min(40, 24 + 2*age) for age in range(1, DEADLINE-support+1))


def verify(parent, rows, target, pads, release, play):
    at, _ = COHORTS[release]
    earlier.OUT = OUT
    _, body, indices, original = carry.fm2.read_movie(parent)
    edits = [dict(frame=f, length=1, buttons=earlier.mask(pad)) for f, pad in enumerate(pads, FIRST + 1)]
    assert len(edits) == at - FIRST
    dest = OUT / "later-low-fall.fm2"
    blob = carry.fm2.edited_movie(body, indices, dict(edits=edits))
    if play and not dest.exists():
        dest.write_bytes(blob)
    assert dest.read_bytes() == blob
    export = carry.fm2.read_movie(dest)[3]
    assert export[:FIRST] == original[:FIRST] and export[at:] == original[at:]
    assert all(a[::2] == b[::2] for a, b in zip(original, export, strict=True))
    observed, sha = earlier.original_start(dest, "later-low-fall", FIRST, at, play)
    assert observed[FIRST] == rows[FIRST] and corner.pose(observed[at]) == target
    for f in range(FIRST + 1, at + 1):
        ram = observed[f]
        assert carry.live(ram) and carry.camera(ram) == 770 and ram[0x6d6] == 6
        assert stairs.wall.step(stairs.pose(observed[f-1]), ram[0x6fc]) == stairs.pose(ram)
    assert next(f for f in range(FIRST + 1, at + 1) if observed[f][0x1d] != 0) == release
    assert all(observed[f][0x1d] != 0 for f in range(release, at))
    saved = HERE / "candidates" / dest.name
    if play:
        saved.parent.mkdir(exist_ok=True)
        shutil.copyfile(dest, saved)
    assert carry.digest(saved) == carry.digest(dest)
    cap = next(f for f in range(release, at + 1) if carry.signed(observed[f][0x57]) == -24)
    points = [carry.pose(f, observed[f]) for f in sorted({release, release+10, cap, at})]
    return dict(movie=saved.relative_to(HERE).as_posix(), movie_sha256=carry.digest(dest),
                trace_sha256=sha, first_west_cap=cap, points=points)


def run(play):
    composed, tapes, pinned, controls = authenticate()
    reports, candidates = {}, []
    for label in ("slow-cap", "slow-west"):
        rows = tapes[label]
        for release, (at, _) in COHORTS.items():
            expected = corner.pose(pinned[at]) if (label, release) == ("slow-west", 7632) else None
            report, leader = compare(rows, release, expected)
            reports[f"{label}-{release}"] = report
            if leader:
                target, pads = leader
                position = projection(target[0], at)
                report["favorable_7710_x"] = position/16
                candidates.append((position, at, target[0], label, release, target, pads))
    baseline = projection(carry.x16(pinned[7661]), 7661)
    result = dict(controls=controls, baseline_favorable_7710_x=baseline/16, cohorts=reports)
    if candidates and min(candidates)[0] < baseline:
        position, at, x, label, release, target, pads = min(candidates)
        result["verified"] = dict(root=label, release=release, support=at, x=x/16,
                                  favorable_7710_x=position/16,
                                  replay=verify(composed / f"{label}.fm2", tapes[label], target, pads, release, play))
    return result


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    print(json.dumps(run("--play" in sys.argv[1:]), indent=2))
