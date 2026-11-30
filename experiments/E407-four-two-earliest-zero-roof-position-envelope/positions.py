#!/usr/bin/env python3
"""Compare all full-speed zero-profile positions on the first 4-2 roof frame."""

from collections import Counter, defaultdict
import importlib.util
import json
from pathlib import Path
import sys
from time import monotonic


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
LOCAL = ROOT / "local/experiments"
OUT = LOCAL / "E407"
E404 = HERE.parent / "E404-four-two-shifted-west-roof-support"
spec = importlib.util.spec_from_file_location("shifted_support", E404 / "shifted.py")
shifted = importlib.util.module_from_spec(spec)
spec.loader.exec_module(shifted)

archive = shifted.archive
CAP, START, RELEASE = archive.CAP, shifted.LAND, 7630
WEST, CEILING = archive.first.WEST_SUPPORT, 757 * 16 + 1
CONTROL_CAP, UNION_CAP, WIDTH_CAP, SECONDS = 30_000_000, 35_000_000, 225_000, 120
REVERSE_CAP, REVERSE_SECONDS = 8_000_000, 45
RESIDUES = tuple(range(0, 256, 4))


def controls():
    east = json.loads((shifted.phase.HERE / "evidence.json").read_text())
    west = json.loads((shifted.LEFT.parents[1] / "evidence.json").read_text())
    brakes = json.loads((E404 / "evidence.json").read_text())
    measured, proofs = shifted.reference()
    terrain = shifted.stairs.setup_terrain()
    assert terrain == brakes["observation"]["terrain_sha256"]
    solid = shifted.stairs.wall.solid
    assert solid(768, 64) and not solid(767, 64) and WEST == (768 - 12) * 16
    assert CEILING - WEST + 1 == 18 and CAP == 40
    begin = shifted.phase.FIRST
    trajectory = [archive.turn.corner.pose(measured["east"][f])[:2] for f in range(begin, START + 1)]
    assert all(x == CEILING - (START - begin - i) * CAP and motion[0] == motion[2] == CAP
               for i, (x, motion) in enumerate(trajectory))

    def pose(rows, facing, x, force):
        ram = rows[START]
        end = archive.turn.corner.pose(ram)
        assert end == (x, (CAP, force, CAP, facing, 1, True, 0), 0, 32, 0, 0, 56, 255)
        assert ram[0x70A] == 144 and ram[0x754] == 1 and shifted.camera(ram) == 645
        intended = tuple(ram[i] for i in (0x75F, 0x75C, 0x770, 0x772, 0x74E, 0x750, 0x751, 0x0E, 0xB5))
        assert intended == (3, 1, 1, 3, 1, 47, 0, 8, 1)
        assert all(ram[i] == 0 for i in (0x704, 0x716, 0x70E, 0x747, 0x785))
        return end[:2]

    signature = archive.jump.envelope.falls.signature
    assert signature(56) == signature(0)
    assert east["witness"] == json.loads(json.dumps(proofs["E400"]))
    assert west["observation"]["changed_trace_sha256"] == proofs["E402_trace_sha256"]
    assert west["observation"]["changed_movie_sha256"] == proofs["E402_movie_sha256"]
    assert {int(f) for f in east["preparation"]["minimum_button_changes"]} == set(RESIDUES)
    assert {int(f) for f in west["paths"]} == set(RESIDUES)
    baseline = {
        "E401-east": (pose(measured["east"], 1, CEILING, 140), east["forward"],
                      proofs["E400"]["archives"][-1]),
        "E402-west": (pose(measured["west"], 2, CEILING, 164), west["continuation"],
                      dict(movie_sha256=proofs["E402_movie_sha256"], trace_sha256=proofs["E402_trace_sha256"])),
    }
    for label, facing, force in (("east", 1, 196), ("west", 2, 20)):
        case = brakes["observation"]["cases"][label]
        movie = E404 / "candidates" / f"{label}.fm2"
        rows, sha = shifted.stairs.pinned(LOCAL / f"E404/fceux-{label}-001", movie, shifted.BRANCH, START)
        assert case["eligible"] and case["trace_sha256"] == sha and case["movie_sha256"] == archive.digest(movie)
        assert shifted.validate_shift(label, rows, measured[label]) == (True, 191, None)
        arm = brakes["arms"][label]
        assert {int(f) for f in arm["preparation"]["minimum_toggles"]} == set(RESIDUES)
        baseline[f"E404-{label}"] = (pose(rows, facing, CEILING - 1, force), arm["forward"],
                                     dict(movie_sha256=case["movie_sha256"], trace_sha256=sha))
    gate = east["fall_gates"]["gate_sha256"]
    assert west["fall_gates"]["gate_sha256"] == brakes["fall_gates"]["gate_sha256"] == gate
    return baseline, dict(terrain_sha256=terrain, cap_anchor=begin, cap_anchor_x=trajectory[0][0] / 16,
                          cap_line_updates=len(trajectory) - 1, west_support=WEST / 16, ceiling=CEILING / 16,
                          gate_sha256=gate)


def seed(x, shape, supported):
    return {(x, (shape[0], force, *shape[2:])): supported for force in RESIDUES}


def forward(goals, roots, ceiling, limit, deadline, label):
    def pace(frame):
        return ceiling + (frame - START) * CAP

    masks, releases = archive.bit_masks(goals, pace)
    active, admitted = defaultdict(int), Counter()
    for (x, motion), controller_backed in roots.items():
        bit = 1 << (ceiling - x)
        if masks[START].get(motion[0], 0) & bit:
            active[motion] |= bit
            admitted["controller_backed" if controller_backed else "grant"] += 1
    layers = {START: active}
    matches = defaultdict(int)
    counts = dict(distinct_origins=len(roots), admitted_origins=admitted.total(), added_origins=admitted.total(),
                  advances=0, phase_advances=0, widest=admitted.total(), matches=0)
    problem = None
    for date in range(START + 1, RELEASE + 1):
        following = defaultdict(int)
        allowed = masks[date]
        gates = releases.get(date, {})
        for motion, positions in active.items():
            width = positions.bit_count()
            for after, _ in archive.turn.ground_moves(motion):
                if counts["advances"] + width > limit or monotonic() >= deadline:
                    problem = dict(date=date, limit="movement" if counts["advances"] + width > limit else "time")
                    break
                counts["phase_advances"] += 1
                counts["advances"] += width
                moved = positions << (CAP - after[0])
                ordinary = moved & allowed.get(after[0], 0)
                if ordinary:
                    following[after] |= ordinary
                if gates and (winners := moved & gates.get(after[:6], 0)):
                    matches[after] |= winners
            if problem:
                break
        if problem:
            break
        width = sum(positions.bit_count() for positions in following.values())
        counts["widest"] = max(counts["widest"], width)
        if width > WIDTH_CAP:
            problem = dict(date=date, limit="width")
            break
        layers[date] = active = following
        if date in (7558, 7596, 7620, RELEASE):
            print(f"{label} f{date}: {width:,} states, {counts['advances']:,} moves", file=sys.stderr, flush=True)
    counts["matches"] = sum(positions.bit_count() for positions in matches.values())
    report = dict(counts=counts, admitted=dict(admitted), last_complete=max(layers), interrupted=problem)
    return report, layers, matches, pace


def recover(roots, layers, matches, pace, goals):
    winning = {RELEASE: matches}
    checks = 0
    deadline = monotonic() + REVERSE_SECONDS
    for date in range(RELEASE, START, -1):
        if not winning[date]:
            return dict(roots=[], witness=None, checks=checks, interrupted=None)
        predecessors = defaultdict(int)
        for prior, positions in layers[date - 1].items():
            for after, _ in archive.turn.ground_moves(prior):
                bits = winning[date].get(after, 0)
                if not bits:
                    continue
                width = positions.bit_count()
                if checks + width > REVERSE_CAP or monotonic() >= deadline:
                    limit = "movement" if checks + width > REVERSE_CAP else "time"
                    return dict(roots=[], witness=None, checks=checks, interrupted=dict(date=date, limit=limit))
                checks += width
                overlap = positions & (bits >> (CAP - after[0]))
                if overlap:
                    predecessors[prior] |= overlap
        winning[date - 1] = predecessors
    supported = [(x, motion, backed) for (x, motion), backed in roots.items()
                 if winning[START].get(motion, 0) & (1 << (pace(START) - x))]
    assert supported
    x, motion, _ = supported[0]
    loss, pads = pace(START) - x, []
    for date in range(START + 1, RELEASE + 1):
        motion, loss, pad = next((after, loss + CAP - after[0], pad)
                                 for after, pad in archive.turn.ground_moves(motion)
                                 if winning[date].get(after, 0) & (1 << (loss + CAP - after[0])))
        pads.append(pad)
    position = pace(RELEASE) - loss
    (score, support_date, support), air = goals[RELEASE][position, (*motion[:6], 0)]
    witness = dict(x=x / 16, motion=supported[0][1], steering=pads, release_x=position / 16,
                   release_motion=motion, fall=list(air), support_date=support_date, support=support,
                   projection=score / 16)
    return dict(roots=[dict(x=x / 16, motion=motion, controller_backed=backed) for x, motion, backed in supported],
                witness=witness, checks=checks, interrupted=None)


def compare():
    references, receipt = controls()
    _, tiles, prelock = archive.first.prelock.controls()
    goals, falls = archive.zero.backwards(tiles)
    assert list(goals) == [RELEASE] and len(goals[RELEASE]) == 56
    assert falls["gate_sha256"] == receipt["gate_sha256"]
    report = dict(receipt=receipt, fall_gates=falls, prelock_controls=prelock, controls={})
    deadline, remaining = monotonic() + SECONDS, CONTROL_CAP
    for label, ((x, measured), previous, proof) in references.items():
        current, *_ = forward(goals, seed(x, measured, True), x, remaining, deadline, label)
        remaining -= current["counts"]["advances"]
        agrees = current["counts"] == previous["counts"] and current["last_complete"] == previous["last_complete"]
        report["controls"][label] = dict(current, x=x / 16, motion=measured, proof=proof, matches_archive=agrees)
        if current["interrupted"] or not agrees:
            return dict(report, union=None, recovery=None)

    measured_poses = {(x, motion[3]) for (x, motion), _, _ in references.values()}
    shapes = {motion[3]: motion for (_, motion), _, _ in references.values()}
    roots = {}
    for x in range(WEST, CEILING + 1):
        for facing, motion in shapes.items():
            roots.update(seed(x, motion, (x, facing) in measured_poses))
    assert len(roots) == 2_304 and sum(roots.values()) == 256
    result, layers, matches, pace = forward(goals, roots, CEILING, UNION_CAP, deadline, "union")
    if matches:
        print(f"Union found {result['counts']['matches']} exact release states", file=sys.stderr, flush=True)
    reverse = recover(roots, layers, matches, pace, goals) if matches else None
    return dict(report, union=result, recovery=reverse)


if __name__ == "__main__":
    result = compare()
    encoded = json.dumps(result, indent=2, sort_keys=True) + "\n"
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "comparison.json").write_text(encoded)
    print(encoded, end="")
