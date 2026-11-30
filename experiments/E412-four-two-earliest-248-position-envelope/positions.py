#!/usr/bin/env python3
"""Bound stock ground steering from every earliest full-speed 248-signature X."""

from collections import Counter
import importlib.util
import json
from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
EXPERIMENTS = HERE.parent
LOCAL = ROOT / "local/experiments"
OUT = LOCAL / "E412"
E400 = EXPERIMENTS / "E400-four-two-west-pipe-lip-jump"
E408 = EXPERIMENTS / "E408-four-two-earliest-left-248-roof"
START, FLOOR, CAP = 7546, 756 * 16, 40
CEILING = 757 * 16 + 1
RESIDUES = tuple(range(0, 256, 4))

spec = importlib.util.spec_from_file_location("roof_position_reference",
                                              EXPERIMENTS / "E401-four-two-early-roof-force-phases/phases.py")
phase = importlib.util.module_from_spec(spec)
spec.loader.exec_module(phase)
archive, stairs = phase.archive, phase.stairs


def load(path):
    return json.loads(path.read_text())


def controls():
    east = load(E400 / "evidence-first.json")
    west = load(E408 / "evidence.json")
    east_pin = next(row for row in east["roofs"]["selected"] if row["phase"] == 248)
    west_pin = west["observation"]
    specifications = (
        (1, E400 / "candidates/west-lip-248-roof.fm2", LOCAL / "E400/fceux-roof-1-001", 7520, east_pin,
         {140}, load(E400 / "evidence.json")["phases"]["248"]["result"]),
        (2, E408 / "candidates/earliest-left-248.fm2", LOCAL / "E408/fceux-arrival-001", 7484, west_pin,
         {int(force) for force in west["paths"]}, west["release"]),
    )
    terrain = stairs.setup_terrain()
    assert terrain == east["first"]["control"]["terrain_sha256"] == west_pin["terrain_sha256"]
    assert stairs.wall.solid(768, 64) and not stairs.wall.solid(767, 64)
    assert FLOOR == archive.first.WEST_SUPPORT == (768 - 12) * 16
    assert CEILING - FLOOR + 1 == 18 and CAP == archive.CAP
    classify = archive.jump.envelope.falls.signature
    assert classify(136) == classify(248)

    inherited, _, _, _, _ = phase.pinned_arrival()
    x0, motion = archive.turn.corner.pose(inherited[phase.FIRST])[:2]
    assert motion[0] == motion[2] == CAP and x0 == 62 * 16 + 1
    assert x0 + (START - phase.FIRST) * CAP == CEILING
    assert all(archive.turn.corner.pose(inherited[f])[0] == x0 + (f - phase.FIRST) * CAP
               for f in range(phase.FIRST, START + 1))

    shapes, observed = {}, {}
    for facing, movie, folder, start, receipt, backed, previous in specifications:
        rows, trace_sha = stairs.pinned(folder, movie, start, START)
        sha = archive.digest(movie)
        assert trace_sha == receipt["trace_sha256"] and sha == receipt["movie_sha256"]
        ram = rows[START]
        x, motion, *support = archive.turn.corner.pose(ram)
        assert (x, motion, support) == (CEILING, (40, 140, 40, facing, 1, True, 0), [0, 32, 0, 0, 136, 255])
        assert (ram[0x70A], ram[0x754], ram[0x71A] * 256 + ram[0x71C]) == (144, 1, 645)
        assert tuple(ram[a] for a in (0x075F, 0x075C, 0x0770, 0x0772, 0x074E, 0x0750, 0x0751, 0x0E, 0xB5)) == (
            3, 1, 1, 3, 1, 47, 0, 8, 1)
        assert not any(ram[a] for a in (0x704, 0x716, 0x70E, 0x747, 0x785))
        assert all(archive.turn.corner.pose(row)[0] == x0 + (f - phase.FIRST) * CAP for f, row in rows.items())
        assert previous["last_complete"] == 7631 and previous["interrupted"] is None and previous["counts"]["matches"] == 0
        shapes[facing] = (motion, backed, movie, sha)
        observed[facing] = dict(movie=str(movie.relative_to(ROOT)), movie_sha256=sha, trace_sha256=trace_sha,
                                motion=motion, x=x / 16, fraction=136, fall_force=144,
                                verified_residues=sorted(backed), prior_counts=previous["counts"])
    assert len(shapes[1][1]) == 1 and set(shapes[2][1]) == set(RESIDUES)
    return shapes, dict(terrain_sha256=terrain, west_support=FLOOR / 16, cap_anchor=phase.FIRST,
                        cap_anchor_x=x0 / 16, cap_line_updates=START - phase.FIRST,
                        ceiling=CEILING / 16, controls=observed)


def compare():
    shapes, receipt = controls()
    roots = {}
    for x in range(FLOOR, CEILING + 1):
        for (motion, backed, movie, sha) in shapes.values():
            for force in RESIDUES:
                key = motion[0], force, *motion[2:]
                supported = x == CEILING and force in backed
                roots[x, key] = dict(movie=str(movie.relative_to(ROOT)), movie_sha256=sha, controller_backed=supported)
    assert len(roots) == 2_304 and sum(row["controller_backed"] for row in roots.values()) == 65
    _, tiles, prelock = archive.first.prelock.controls()
    goals, falls = archive.first.phases.grounded.backward_falls(tiles)
    assert {date: len(rows) for date, rows in goals.items()} == {7630: 416, 7631: 528}
    classify, bit_masks = Counter(), archive.bit_masks

    def count_admissions(goals, pace):
        necessary, releases = bit_masks(goals, pace)
        for (x, motion), row in roots.items():
            if necessary[START].get(motion[0], 0) & (1 << (pace(START) - x)):
                kind = "controller_backed" if row["controller_backed"] else "grant"
                classify[kind] += 1
        return necessary, releases

    archive.bit_masks = count_admissions
    archive.MAX_MOVES, archive.MAX_WIDTH, archive.MAX_SECONDS = 65_000_000, 250_000, 120
    union = archive.search(248, goals, {(248, START): roots}, CEILING)
    union.pop("earliest_archived_supports")
    assert classify.total() == union["counts"]["admitted_origins"]
    result = dict(receipt=receipt, prelock_controls=prelock, fall_gates=falls,
                  starting_states=dict(controller_backed=65, grant=2239), admitted=dict(classify), union=union)
    return result


if __name__ == "__main__":
    result = compare()
    encoded = json.dumps(result, indent=2) + "\n"
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "comparison.json").write_text(encoded)
    print(encoded, end="")
