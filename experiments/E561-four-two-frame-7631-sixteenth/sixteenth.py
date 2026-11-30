#!/usr/bin/env python3
"""Compare the stock NES 4-2 7631 release to the measured local support."""

import argparse
import importlib.util
import json
from pathlib import Path
import shutil

HERE = Path(__file__).resolve().parent
EXP = HERE.parent
ROOT = HERE.parents[1]
LOCAL = ROOT / "local/experiments"
OUT = LOCAL / "E561"
BRANCH, RELEASE, SUPPORT = 7615, 7631, 7659
TARGET = 15004
E518 = EXP / "E518-four-two-early-high-pipe-chain/candidates/third-high-pipe-repaired-suffix.fm2"
ORIGINS = {
    "e132": (EXP / "E132-four-two-earlier-roof-force/candidates/nearest-support.fm2",
             LOCAL / "E132/fceux-nearest-001", 64),
    "e345": (EXP / "E345-four-two-roof-turn-composition/candidates/facing-three-return.fm2",
             LOCAL / "E345/fceux-witness-01", 120),
}
spec = importlib.util.spec_from_file_location(
    "earlier_ground", EXP / "E534-four-two-earlier-e278-lip-brake/brake.py"
)
earlier = importlib.util.module_from_spec(spec)
spec.loader.exec_module(earlier)
earlier.OUT, earlier.START = OUT, BRANCH
carry, corner, turn, roof, stairs = earlier.carry, earlier.corner, earlier.turn, earlier.roof, earlier.stairs


def check_motion(before, after, frame, tiles):
    if frame <= RELEASE:
        turn.check_ground(before, after)
    else:
        assert corner.step(corner.pose(before), after[0x6fc] & 3, tiles, 144) == corner.pose(after)


def controls(label, parent):
    movie, folder, force = parent
    samples, trace = carry.pin_samples(movie, folder)
    assert carry.fm2.read_movie(movie)[3][:7161] == carry.fm2.read_movie(earlier.SOURCE)[3][:7161]
    root = samples[BRANCH]
    assert (carry.x16(root), root[0xce], root[0x1d], root[0x57], root[0x705], root[0x416]) == (
        14873, 32, 0, 40, force, 248)
    current = samples[SUPPORT]
    assert (carry.x16(current), current[0xce], current[0x1d], current[0x57]) == (TARGET, 128, 0, 232)
    tiles = roof.terrain(root)
    for f in range(BRANCH+1, SUPPORT+1):
        assert roof.terrain(samples[f]) == tiles
        assert carry.live(samples[f]) and carry.camera(samples[f]) == 770 and samples[f][0x6d6] == 6
        check_motion(samples[f-1], samples[f], f, tiles)
    return samples, tiles, dict(origin=label, movie_sha256=carry.digest(movie), trace_sha256=trace,
                                verified_moves=SUPPORT-BRANCH, root=carry.pose(BRANCH, root),
                                release=carry.pose(RELEASE, samples[RELEASE]), support=carry.pose(SUPPORT, current))


def compare(samples, tiles):
    x, motion, state, *vertical, bits = corner.pose(samples[BRANCH])
    assert not state and bits == 255
    options = earlier.speed_grant()
    reverse = earlier.reverse_ground(x, RELEASE, SUPPORT, TARGET, options)
    assert (reverse[BRANCH][motion[0]] >> x) & 1
    active = {(x, motion): b""}
    moves, widths, stopped = 0, {}, None
    for f in range(BRANCH+1, SUPPORT+1):
        if f <= RELEASE:
            active, used = earlier.grounded(active, f, RELEASE, reverse[f], samples, options, vertical)
        else:
            active, used = earlier.falling(active, f, SUPPORT, TARGET, samples, tiles)
        moves += used
        widths[f] = len(active)
        if moves > earlier.MOVE_LIMIT or len(active) > earlier.WIDTH_LIMIT:
            stopped = f
            break
        current = corner.pose(samples[f])
        assert (current[:2] if f < RELEASE else current) in active
    if stopped is not None:
        return dict(advances=moves, widths=widths, stopped=stopped), None
    positions = sorted({p[0]/16 for p in active})
    leading = min(active, key=lambda key: (key[0], key[1][1], active[key]))
    report = dict(advances=moves, widths=widths, stopped=None, supports=len(active),
                  x_positions=positions, landing_forces=sorted({p[1][1] for p in active}),
                  best_x=leading[0]/16)
    return report, (leading, active[leading]) if leading[0] < TARGET else None


def ground_input_classes(samples, frame):
    choices = turn.GROUND.copy()
    inherited = samples[frame][0x6fc]
    choices[roof.input_class(inherited, True, True)] = inherited
    return choices


def bit_positions(bits):
    while bits:
        first = bits & -bits
        yield first.bit_length()-1
        bits ^= first


def find_ground_path(layers, departure, samples):
    x, motion = departure[:2]
    reversed_path, checks = [], 0
    for frame in range(RELEASE, BRANCH, -1):
        preceding_x = x-motion[0]
        classes = ground_input_classes(samples, frame)
        choices = []
        for old, positions in layers[frame-1].items():
            if not (positions >> preceding_x) & 1:
                continue
            for args, pad in classes.items():
                checks += 1
                if roof.advance(old, args) == motion:
                    choices.append((pad, old))
            assert checks <= 2_000_000
        pad, motion = min(choices)
        reversed_path.append(pad)
        x = preceding_x
    return bytes(reversed(reversed_path)), checks


def compare_packed(samples, tiles):
    x, motion, state, *vertical, sides = corner.pose(samples[BRANCH])
    assert state == 0 and sides == 255
    options = earlier.speed_grant()
    reverse = earlier.reverse_ground(x, RELEASE, SUPPORT, TARGET, options)
    layer = {motion: 1 << x}
    proven, widths = {BRANCH: layer}, {}
    represented, arithmetic = 0, 0
    for frame in range(BRANCH+1, RELEASE+1):
        choices = ground_input_classes(samples, frame)
        following = {}
        for key, xpositions in layer.items():
            represented += xpositions.bit_count()*len(choices)
            for args in choices:
                change = roof.advance(key, args)
                speed = change[0]
                assert speed in options[key[0]]
                moved = xpositions << speed if speed >= 0 else xpositions >> -speed
                moved &= reverse[frame].get(speed, 0)
                arithmetic += 1
                if moved:
                    following[change] = following.get(change, 0) | moved
        actual_x, actual_motion = corner.pose(samples[frame])[:2]
        assert (following[actual_motion] >> actual_x) & 1
        widths[frame] = sum(bitset.bit_count() for bitset in following.values())
        if represented > 30_000_000 or widths[frame] > 850_000:
            return dict(ground_moves=represented, ground_ops=arithmetic, ground_widths=widths,
                        stopped=frame), None
        proven[frame] = layer = following
    states = [(xpos, key, 2, *vertical, 255) for key, bits in layer.items()
              for xpos in bit_positions(bits)]
    active = {item: index.to_bytes(3, "big") for index, item in enumerate(states)}
    ground = dict(ground_moves=represented, ground_ops=arithmetic, ground_widths=widths,
                  release_states=len(states))
    air_checks, air_widths = 0, {}
    for f in range(RELEASE+1, SUPPORT+1):
        active, advances = earlier.falling(active, f, SUPPORT, TARGET, samples, tiles)
        air_checks += advances
        air_widths[f] = len(active)
        if air_checks > 12_000_000 or len(active) > 350_000:
            return ground | dict(air_moves=air_checks, air_widths=air_widths, stopped=f), None
        assert corner.pose(samples[f]) in active
    ending = min(active, key=lambda item: (item[0], item[1][1], active[item]))
    result = ground | dict(air_moves=air_checks, air_widths=air_widths, stopped=None,
                           x_positions=sorted({p[0]/16 for p in active}), supports=len(active),
                           landing_forces=sorted({p[1][1] for p in active}), best_x=ending[0]/16)
    if ending[0] == TARGET:
        return result, None
    history = active[ending]
    prep, checks = find_ground_path(proven, states[int.from_bytes(history[:3], "big")], samples)
    return result | dict(predecessor_checks=checks), (ending, prep+history[3:])


def replay(label, parent, target, history, samples, tiles, play):
    _, lines, indices, original = carry.fm2.read_movie(parent)
    changed = {f: raw if f <= RELEASE else (samples[f][0x6fc] & ~3) | raw
               for raw, f in zip(history, range(BRANCH+1, SUPPORT+1), strict=True)}
    edits = [dict(frame=f, length=1, buttons=earlier.mask(raw)) for f, raw in changed.items()]
    incoming = OUT / f"{label}-faster-support.fm2"
    expected = carry.fm2.edited_movie(lines, indices, dict(edits=edits))
    if play and not incoming.exists():
        incoming.write_bytes(expected)
    assert incoming.read_bytes() == expected
    export = carry.fm2.read_movie(incoming)[3]
    assert export[:BRANCH] == original[:BRANCH] and export[SUPPORT:] == original[SUPPORT:]
    assert all(a[0] == b[0] and a[2] == b[2] for a, b in zip(original, export, strict=True))
    actual, digest = earlier.original_start(incoming, f"{label}-support", BRANCH, SUPPORT, play)
    assert actual[BRANCH] == samples[BRANCH]
    assert corner.pose(actual[SUPPORT]) == target
    for frame in range(BRANCH+1, SUPPORT+1):
        check_motion(actual[frame-1], actual[frame], frame, tiles)
    completed = carry_return(incoming, actual[SUPPORT], label, play)
    retained = HERE / "candidates" / f"{label}-west-support.fm2"
    if play and not retained.exists():
        retained.parent.mkdir(exist_ok=True)
        shutil.copyfile(incoming, retained)
    assert carry.digest(retained) == carry.digest(incoming)
    return dict(trace_sha256=digest, movie_sha256=carry.digest(retained), movie=retained.name,
                matched_moves=SUPPORT-BRANCH, release=carry.pose(RELEASE, actual[RELEASE]),
                support=carry.pose(SUPPORT, actual[SUPPORT]), return_check=completed)


def carry_return(incoming, standing, label, play):
    existing, _ = carry.pin_samples(E518, LOCAL / "E518/fceux-repaired-minimal")
    original, changed = stairs.pose(existing[SUPPORT]), stairs.pose(standing)
    if original._replace(x=changed.x) != changed:
        return None
    after = carry.fm2.read_movie(E518)[3]
    _, lines, indices, before = carry.fm2.read_movie(incoming)
    text = stairs.movie_pads(E518)
    assert len(before) == len(after) and all(a[::2] == b[::2] for a, b in zip(before, after, strict=True))
    edits = [dict(frame=f, length=1, buttons=text[f-1]) for f in range(SUPPORT+1, len(after)+1)
             if before[f-1][1] != after[f-1][1]]
    new = OUT / f"{label}-fixed-return.fm2"
    if play and not new.exists():
        new.write_bytes(carry.fm2.edited_movie(lines, indices, dict(edits=edits)))
    checked = carry.fm2.read_movie(new)[3]
    assert checked[:SUPPORT] == before[:SUPPORT] and checked[SUPPORT:] == after[SUPPORT:]
    actual, trace = earlier.original_start(new, f"{label}-fixed-return", SUPPORT, 7940, play)
    assert actual[SUPPORT] == standing
    pipes = [f for f, raw in actual.items() if raw[0x0e] == 3 and earlier.return_path.trim.world_eight(raw)]
    playable = next((f for f, raw in actual.items() if pipes and f > pipes[0] and raw[0x0e] == 8
                     and earlier.return_path.trim.world_eight(raw)), None)
    return dict(movie_sha256=carry.digest(new), trace_sha256=trace,
                x_on_7710=carry.x16(actual[7710])/16, latch=min(pipes, default=None), playable_8_1=playable)


def run(play, initial):
    results = {}
    old = carry.load(OUT / "report.json") if not initial else None
    for label, parent in ORIGINS.items():
        current, tiles, proof = controls(label, parent)
        if initial:
            report, candidate = compare(current, tiles)
        else:
            report, candidate = compare_packed(current, tiles)
            earlier_widths = old["origins"][label]["exact"]["widths"]
            assert all(report["ground_widths"][int(frame)] == width for frame, width in earlier_widths.items())
            report["matching_initial_layers"] = len(earlier_widths)
        real = replay(label, parent[0], *candidate, current, tiles, play) if candidate else None
        results[label] = dict(controls=proof, exact=report, pinned=real)
    result = dict(compared_support_x=TARGET/16, origins=results)
    if old:
        result["initial_receipt_sha256"] = carry.digest(OUT / "report.json")
        result["initial_stops"] = {label: {key: entry["exact"][key] for key in ("advances", "stopped")}
                                   for label, entry in old["origins"].items()}
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--play", action="store_true")
    parser.add_argument("--initial", action="store_true")
    args = parser.parse_args()
    print(json.dumps(run(args.play, args.initial), indent=2))
