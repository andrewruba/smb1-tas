#!/usr/bin/env python3
"""Compare the original NES roof turn from three earlier measured offsets."""

import argparse
from importlib.util import module_from_spec, spec_from_file_location
import json
from pathlib import Path
import shutil


HERE = Path(__file__).resolve().parent
EXP = HERE.parent
LOCAL = HERE.parents[1] / "local/experiments"
OUT = LOCAL / "E579"
E564 = EXP / "E564-four-two-early-low-pipe-launch"
E569 = EXP / "E569-four-two-sixteenth-roof-release"
ARCHIVE = LOCAL / "E564/ground-retune"
FIRST, GATE = 7615, 7710
DATES = {7630: (7658, 15061), 7631: (7659, 15004), 7632: (7660, 14979)}
ROOTS = {
    "usual": ("j7411-a9-ground-0-3", (14873, 12), (7631,)),
    "west-one": ("j7411-a9-ground-1-3", (14872, 12), (7632,)),
    "west-four": ("j7411-a9-ground-1-2", (14869, 240), ()),
}

spec = spec_from_file_location("measured_turn", EXP / "E561-four-two-frame-7631-sixteenth/sixteenth.py")
previous = module_from_spec(spec)
spec.loader.exec_module(previous)
carry, corner, earlier, roof, stairs = (
    previous.carry, previous.corner, previous.earlier, previous.roof, previous.stairs
)
previous.BRANCH = earlier.START = FIRST
earlier.OUT = OUT


def authenticate(play):
    terrain_hash = stairs.setup_terrain()
    receipt = carry.load(ARCHIVE / "run.json")
    native_trace = carry.digest(ARCHIVE / "trace.csv")
    assert receipt["status"] == "complete" and receipt["outputs_sha256"]["trace.csv"] == native_trace
    labels = {entry[0]: name for name, entry in ROOTS.items()}
    native = {name: {} for name in ROOTS}
    for label, f, ram in carry.observed(ARCHIVE):
        if label in labels and FIRST <= f <= 7660:
            native[labels[label]][f] = ram
    source = carry.fm2.read_movie(earlier.SOURCE)[3][:7161]
    parents, proof = {}, {}
    for name, (label, (x16, force), baseline_dates) in ROOTS.items():
        movie = ARCHIVE / "candidates" / f"{label}.fm2"
        movie_sha = carry.digest(movie)
        assert receipt["candidate_sha256"][movie.name] == movie_sha
        assert carry.fm2.read_movie(movie)[3][:7161] == source
        rows = native[name]
        root = rows[FIRST]
        assert (carry.x16(root), root[0x705], root[0x57], root[0x416]) == (x16, force, 40, 248)
        assert (root[0xce], root[0x1d], root[0x33], root[0x490]) == (32, 0, 1, 255)
        tiles = roof.terrain(root)
        for f, ram in rows.items():
            assert carry.live(ram) and carry.camera(ram) == 770 and ram[0x6d6] == 6
            assert roof.terrain(ram) == tiles
            if f > FIRST:
                assert stairs.wall.step(stairs.pose(rows[f-1]), ram[0x6fc]) == stairs.pose(ram), (name, f)
        checked = None
        if name == "usual":
            original = E564 / "candidates/early-low-pipe.fm2"
            pinned, trace = carry.pin_samples(original, LOCAL / "E564/fceux-early-low-pipe-offscreen")
            assert carry.digest(original) == movie_sha and all(pinned[f] == ram for f, ram in rows.items())
            checked = (rows, trace, movie_sha)
        elif name == "west-one":
            original = E569 / "candidates/west-7632-support.fm2"
            edits = carry.fm2.read_movie(original)[3]
            assert edits[:7627] == carry.fm2.read_movie(movie)[3][:7627]
            pinned, trace = earlier.original_start(original, "west-one-control", FIRST, 7660, play)
            assert all(pinned[f] == rows[f] for f in range(FIRST, 7628))
            assert all(stairs.pose(pinned[f]) == stairs.pose(rows[f]) for f in range(7628, 7632))
            for f in range(FIRST + 1, 7661):
                assert stairs.wall.step(stairs.pose(pinned[f-1]), pinned[f][0x6fc]) == stairs.pose(pinned[f])
            checked = (pinned, trace, carry.digest(original))
        parents[name] = (movie, rows, tiles, baseline_dates, checked[0] if checked else None)
        proof[name] = dict(root=carry.pose(FIRST, root), movie_sha256=movie_sha,
                           pinned_trace_sha256=checked[1] if checked else None,
                           pinned_movie_sha256=checked[2] if checked else None)
    return parents, dict(native_trace_sha256=native_trace, terrain_sha256=terrain_hash, origins=proof)


def packed_ground(rows, release, support, target, expected):
    x, motion, _, *vertical, _ = corner.pose(rows[FIRST])
    options = earlier.speed_grant()
    reverse = earlier.reverse_ground(x, release, support, target, options)
    layer = {motion: 1 << x} if reverse[FIRST].get(motion[0], 0) >> x & 1 else {}
    predecessors, widths = {FIRST: layer}, {}
    represented, shifts, cutoff = 0, 0, None
    for f in range(FIRST + 1, release + 1):
        choices = previous.ground_input_classes(rows, f)
        following = {}
        for key, positions in layer.items():
            represented += positions.bit_count() * len(choices)
            for args in choices:
                after = roof.advance(key, args)
                speed = after[0]
                assert speed in options[key[0]]
                moved = positions << speed if speed >= 0 else positions >> -speed
                moved &= reverse[f].get(speed, 0)
                shifts += 1
                if moved:
                    following[after] = following.get(after, 0) | moved
        if expected is not None:
            exact_x, exact_motion = corner.pose(expected[f])[:2]
            assert following.get(exact_motion, 0) >> exact_x & 1, f
        widths[f] = sum(positions.bit_count() for positions in following.values())
        if represented > 32_000_000 or widths[f] > 1_000_000:
            cutoff = f
            break
        predecessors[f] = layer = following
        if not following:
            break
    starts = []
    if cutoff is None:
        starts = [(pos, key, 2, *vertical, 255) for key, mask in layer.items() for pos in previous.bit_positions(mask)]
    return starts, predecessors, dict(ground_moves=represented, ground_shifts=shifts, ground_widths=widths,
                                      release_states=len(starts), cutoff=cutoff)


def compare(rows, release, tiles, expected):
    support, target = DATES[release]
    starts, previous_layers, report = packed_ground(rows, release, support, target, expected)
    active = {pose: n.to_bytes(3, "big") for n, pose in enumerate(starts)}
    air_moves, widths = 0, {}
    winner = None
    for f in range(release + 1, support + 1):
        if not active:
            break
        active, moves = earlier.falling(active, f, support, target, rows, tiles)
        air_moves += moves
        widths[f] = len(active)
        if expected is not None:
            assert corner.pose(expected[f]) in active, f
        if air_moves > 12_000_000 or len(active) > 350_000:
            report["cutoff"] = f
            break
    terminal = active if report["cutoff"] is None else {}
    x = min((pose[0] for pose in terminal), default=None)
    report.update(air_moves=air_moves, air_widths=widths, positions=sorted({s[0]/16 for s in terminal}),
                  supports=len(terminal) if report["cutoff"] is None else None,
                  best_x=x/16 if x is not None else None,
                  forces_at_best=sorted({s[1][1] for s in terminal if s[0] == x}),
                  matched_physical_control=expected is not None and report["cutoff"] is None)
    if x is not None and x < target:
        winning_pose = min((s for s in terminal if s[0] == x), key=lambda s: (s[1][1], terminal[s]))
        indices = terminal[winning_pose]
        previous.RELEASE = release
        ground, work = previous.find_ground_path(previous_layers, starts[int.from_bytes(indices[:3], "big")], rows)
        report["predecessor_checks"] = work
        winner = winning_pose, ground + indices[3:]
    return report, winner


def projection(x, support):
    return x - sum(min(40, 24 + 2*age) for age in range(1, GATE-support+1))


def verify(name, movie, rows, release, leader, play):
    target, pads = leader
    support, _ = DATES[release]
    _, body, indices, prior = carry.fm2.read_movie(movie)
    edits = [dict(frame=f, length=1, buttons=earlier.mask(pad if f <= release else rows[f][0x6fc] & ~3 | pad))
             for f, pad in zip(range(FIRST + 1, support + 1), pads, strict=True)]
    tape = OUT / "earlier-offset-support.fm2"
    material = carry.fm2.edited_movie(body, indices, dict(edits=edits))
    if play and not tape.exists():
        tape.write_bytes(material)
    assert tape.read_bytes() == material
    edited = carry.fm2.read_movie(tape)[3]
    assert edited[:FIRST] == prior[:FIRST] and edited[support:] == prior[support:]
    assert all(a[::2] == b[::2] for a, b in zip(prior, edited, strict=True))
    actual, sha = earlier.original_start(tape, "earlier-offset-support", FIRST, support, play)
    assert actual[FIRST] == rows[FIRST] and corner.pose(actual[support]) == target
    assert next(f for f in range(FIRST + 1, support + 1) if actual[f][0x1d] != 0) == release
    assert all(actual[f][0x1d] != 0 for f in range(release, support))
    for f in range(FIRST + 1, support + 1):
        assert stairs.wall.step(stairs.pose(actual[f-1]), actual[f][0x6fc]) == stairs.pose(actual[f]), f
    saved = HERE / "candidates" / tape.name
    if play:
        saved.parent.mkdir(exist_ok=True)
        shutil.copyfile(tape, saved)
    assert carry.digest(saved) == carry.digest(tape)
    return dict(origin=name, release=carry.pose(release, actual[release]), support=carry.pose(support, actual[support]),
                preceding=carry.pose(support-1, actual[support-1]),
                favorable_7710_x=projection(target[0], support)/16, movie=saved.relative_to(HERE).as_posix(),
                movie_sha256=carry.digest(tape), trace_sha256=sha)


def run(play):
    parents, controls = authenticate(play)
    reports, leaders = {}, []
    for name, (_, rows, tiles, needs_control, pinned) in parents.items():
        releases = (7631, 7632) if name == "usual" else tuple(DATES)
        for release in releases:
            support, target = DATES[release]
            expected = pinned if release in needs_control else None
            report, leader = compare(rows, release, tiles, expected)
            reports[f"{name}-{release}"] = dict(support_frame=support, target_x=target/16, **report)
            if leader:
                leaders.append((projection(leader[0][0], support), support, name, release, leader))
    witness = None
    if leaders:
        _, _, name, release, leader = min(leaders)
        movie, rows, *_ = parents[name]
        witness = verify(name, movie, rows, release, leader, play)
    return dict(controls=controls, comparisons=reports, pinned=witness)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--play", action="store_true")
    print(json.dumps(run(parser.parse_args().play), indent=2))
