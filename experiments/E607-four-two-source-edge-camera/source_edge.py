#!/usr/bin/env python3
"""Compare the first source body edge in stock NES controller playback."""

import argparse
import csv
import json
from pathlib import Path
import shutil
import sys

HERE = Path(__file__).resolve().parent
EXP = HERE.parent
ROOT = EXP.parent
OUT = ROOT / "local/experiments/E607"
E599 = EXP / "E599-four-two-left-facing-source-rehop"
E603 = EXP / "E603-four-two-refresh-source-camera"
LAUNCH, OBSERVED, BODY, CLEAR, HOLD, FLOOR, END = 7055, 7138, 7145, 7147, 7161, 7162, 7176
ENTRY_LIMIT, ROOM_END = 7167, 7246
EDGE, WEST, PIPE = 1331 * 16, 1209, bytes((47, 0))

sys.path.insert(0, str(E603))
import pipe_entry
from refresh import arc, at, carry, dry, parent, room, source


def archive():
    _, old, resolved, proof = parent.checked_controls()
    reported = carry.load(E599 / "force-evidence.json")
    batch = OUT.parent / "E599/air-force"
    receipt = carry.load(batch / "run.json")
    move_trace = carry.digest(batch / "trace.csv")
    assert receipt["status"] == "complete" and move_trace == receipt["outputs_sha256"]["trace.csv"]
    assert move_trace == reported["phases"]["trace_sha256"]
    preparation = carry.load(E599 / "evidence.json")["pinned"]["prepared"]
    movie = OUT.parent / "E599/shore-facing/candidates" / f"{preparation}.fm2"
    assert carry.digest(movie) == receipt["hashes_sha256"]["movie"] == reported["parent_movie_sha256"]
    toolchain = carry.load(ROOT / "toolchain.json")
    assert receipt["hashes_sha256"]["rom"] == toolchain["baseline"]["rom_file_sha256"]
    assert carry.digest(ROOT / "external/nesl/build/nesl") == receipt["hashes_sha256"]["runner"]
    tapes = {}
    for name, f, ram in carry.observed(batch):
        if name.startswith("coast") and f in (LAUNCH, *range(OBSERVED, BODY + 1)):
            tapes.setdefault(name, {})[f] = ram
    assert set(tapes) == set(reported["phases"]["actual_phases"])
    for name, tape in tapes.items():
        r = tape[OBSERVED]
        assert (carry.x16(r), carry.camera(r), dry.recovery.vstate(r)) == (
            carry.x16(old[OBSERVED]), carry.camera(old[OBSERVED]), dry.recovery.vstate(old[OBSERVED]))
        assert (r[0x57], r[0x33], r[0x490], r[0x785]) == (40, 2, 255, 0)
        assert r[0x705] == reported["phases"]["actual_phases"][name]["start_force"]
        assert r[0x750:0x752] == PIPE
        assert dry.recovery.terrain(r) == dry.recovery.terrain(old[OBSERVED])
        assert all(abs(carry.x16(tape[f]) // 16 - x) > 17 for f in range(OBSERVED, BODY + 1)
                   for _, _, x, _ in arc.inventories(tape[f]))
    incumbent = carry.load(E603 / "cache-evidence.json")["pinned"]
    pinned, sha = carry.pin_samples(E603 / incumbent["movie"], OUT.parent / "E603" / incumbent["archive"])
    assert sha == incumbent["trace_sha256"] and carry.x16(pinned[HOLD]) == 21483
    assert (carry.camera(pinned[HOLD]), pinned[HOLD][0x785]) == (1210, 1)
    return movie, tapes, resolved, dict(approach_movie=reported["parent_movie_sha256"],
                                        coast_trace=move_trace, control=proof, E603=incumbent)


def edge_phases(tapes, resolve):
    candidates, counts = {}, {}
    work = 0
    for name, tape in tapes.items():
        layer = {dry.observed(tape[OBSERVED]): b""}
        accepted = set()
        for f in range(OBSERVED + 1, BODY + 1):
            following = {}
            for pose, history in layer.items():
                for inputs, pad in dry.choices(False, False):
                    moved = dry.advance(pose, inputs, resolve)
                    after = moved.pose
                    work += 1
                    path = history + bytes((pad,))
                    if (f == BODY and moved.shove == -1 and moved.sides == 254 and
                            EDGE <= after.x < EDGE + 16 and after.camera == WEST and
                            after.vertical[0] == 144 and after.vertical[-1] == 0 and after.motion[2] >= 38):
                        assert after.motion[0] == 0 and after.motion[3] == 2
                        candidates.setdefault(after, (name, path))
                        accepted.add(after)
                    if f < BODY and moved.sides == 255 and after.vertical[-1] != 0:
                        following.setdefault(after, path)
            assert work <= 150_000 and len(following) <= 10_000
            layer = following
        counts[name] = len(accepted)
    return candidates, dict(moves=work, edge_states=len(candidates), phases=counts)


def recover(before, date, resolve):
    pad = 128 if date == 7146 else 64 if date == CLEAR else 65
    grounded = before.vertical[-1] == 0
    launching = date == 7146
    motion = dry.entry.step(before.motion, *dry.entry.input_class(pad, grounded, grounded and not launching))
    x = before.x + motion[0]
    vertical = before.vertical
    if launching:
        phase = (144, *dry.recovery.gravity.leap(before.motion[2])[1:])
        vertical = dry.recovery.gravity.fall(phase, True)
    elif not grounded:
        vertical = dry.recovery.gravity.fall(vertical, False)
    shove, vertical, _, sides = resolve(x, motion[0], motion[4], vertical)
    assert (shove, sides) == ((-1, 254) if launching else (0, 255))
    if shove:
        motion = (0, *motion[1:])
    camera = before.camera + (max(0, x // 16 - before.x // 16) if date > HOLD else 0)
    return dry.Pose(x + 16 * shove, camera, motion, vertical)


def choose(options, resolve):
    comparisons = []
    for body, (coast, path) in options.items():
        poses = {BODY: body}
        for f in range(BODY + 1, FLOOR + 1):
            poses[f] = recover(poses[f - 1], f, resolve)
        foot = poses[FLOOR]
        assert foot.vertical[0] == 128 and foot.vertical[-1] == 0
        held = poses[HOLD]
        rank = (held.camera - held.x // 16, -held.x, -foot.motion[0], -foot.motion[1], coast, path)
        comparisons.append((rank, coast, path, poses))
    comparisons.sort(key=lambda item: item[0])
    seen, leaders = set(), []
    for _, coast, path, poses in comparisons:
        if poses[FLOOR] in seen:
            continue
        leaders.append((coast, path, poses))
        seen.add(poses[FLOOR])
        if len(leaders) == 4:
            break
    return leaders


def export(root, data, leads, resolve, play):
    room.OUT = OUT
    prefix = room.pads(root)
    plans, expected = {}, {}
    for i, (coast, path, poses) in enumerate(leads, 1):
        label = f"edge{i}"
        count = int(coast[-2:])
        edits = {f: prefix[f].replace("R", ".") for f in range(LAUNCH + 1, LAUNCH + 1 + count)}
        edits.update(enumerate(dry.masks(path), OBSERVED + 1))
        edits.update({7146: ".......A", 7147: "......B."})
        plans[label] = tuple(edits.get(f, prefix[f]) if f <= CLEAR else carry.RIGHT for f in range(LAUNCH + 1, END + 1))
        expected[label] = coast, path, poses
    if not plans:
        return {}, None, {}
    tapes, receipt = room.batch("source-edge", root, LAUNCH, END, plans, data["coast00"], 8500, play)
    observed = {}
    for label, tape in tapes.items():
        coast, path, poses = expected[label]
        assert all(tape[f] == data[coast][f] for f in (LAUNCH, OBSERVED))
        for f, pad in enumerate(path, OBSERVED + 1):
            move = parent.step(dry.observed(tape[f - 1]), pad, resolve)
            assert (move.pose, move.scroll, move.sides) == (dry.observed(tape[f]), tape[f][0x6ff], tape[f][0x490])
        assert all(dry.observed(tape[f]) == pose for f, pose in poses.items())
        assert not arc.footing(tape[BODY], 144, 1344, 1376)
        assert tape[BODY][0x1d] == 0 and tape[BODY][0x785] == tape[7146][0x785] == 16
        assert tape[7146][0x1d] == 1 and tape[CLEAR][0x490] == 255 and tape[HOLD][0x785] == 1
        assert all(tape[f][0x750:0x752] == PIPE for f in range(BODY, FLOOR + 1))
        observed[label] = dict(coast=coast, path=dry.masks(path), body=at(BODY, tape[BODY]),
                               second=at(7146, tape[7146]), deadline=at(7160, tape[7160]),
                               held=at(HOLD, tape[HOLD]), foot=at(FLOOR, tape[FLOOR]))
    return tapes, receipt, observed


def retain(name, root, trial, receipt, tape, first, last, play):
    room.OUT = source.OUT = OUT
    candidate = room.candidate(trial, receipt)
    saved = HERE / "candidates" / f"{name}.fm2"
    if play and not saved.exists():
        saved.parent.mkdir(exist_ok=True)
        shutil.copyfile(candidate, saved)
    assert carry.digest(candidate) == carry.digest(saved)
    original, new = (carry.fm2.read_movie(m)[3] for m in (root, saved))
    assert len(original) == len(new) and all(a[0::2] == b[0::2] for a, b in zip(original, new))
    records, proof = source.pin(saved, name, first, last, play)
    assert all(tape[f] == r for f, r in records.items())
    return saved, records, dict(movie=saved.relative_to(HERE).as_posix(), matched=len(records), **proof)


def entry(movie, rows, play):
    resolve = pipe_entry.verified_motion(rows, CLEAR)
    models, candidates = {}, []
    # A fresh jump is out of scope here. The earliest root still has the
    # known clear descent to its first dry floor on 7162.
    assignments = ((CLEAR, 7166, True), (CLEAR, ENTRY_LIMIT, True),
                   (7158, ENTRY_LIMIT, False), (FLOOR, ENTRY_LIMIT, False))
    for start, through, prune in assignments:
        candidate, model = pipe_entry.screen(rows[start], start, resolve, deadline=through, prune=prune)
        models[f"{start}-{through}"] = model
        if candidate:
            date, _, pose = candidate
            candidates.append((date, pose.camera, -pose.x, start, candidate))
    if not candidates:
        return dict(comparisons=models, pinned=None)
    _, _, _, start, (date, path, projected) = min(candidates)
    name = "west-camera-source-entry"
    room.OUT = OUT
    tapes, receipt = room.batch("edge-entry", movie, start, ROOM_END, {name: tuple(dry.masks(path))}, rows, 8500, play)
    _, verified, proof = retain(name, movie, name, receipt, tapes[name], start, ROOM_END, play)
    assert (dry.observed(verified[date]), verified[date][0x6ff], verified[date][0x0e]) == (projected, 0, 3)
    for f in range(date, date + 49):
        r = verified[f]
        assert r[0x0e] == 3 and r[0x750:0x752] == PIPE and carry.camera(r) == projected.camera
    ready = next(f for f in range(date + 49, ROOM_END + 1) if room.ready(verified[f]) and carry.camera(verified[f]) == 0)
    return dict(comparisons=models, pinned=dict(proof, native=source.trimmed(receipt),
                 latch=at(date, verified[date]), ready=at(ready, verified[ready])))


def run(play):
    root, archived, resolve, references = archive()
    phases, ordered = edge_phases(archived, resolve)
    leads = choose(phases, resolve)
    tapes, receipt, observations = export(root, archived, leads, resolve, play)
    report = dict(references=references, ordered=ordered,
                  native=dict(source.trimmed(receipt), observations=observations) if receipt else None)
    if observations:
        winner = max(observations, key=lambda k: (observations[k]["held"]["separation"], observations[k]["held"]["x"], k))
        if observations[winner]["held"]["separation"] >= 133:
            movie, rows, proof = retain("west-camera-body-edge", root, winner, receipt, tapes[winner], OBSERVED, END, play)
            report["pinned"] = dict(case=winner, points=observations[winner], **proof)
            report["entry"] = entry(movie, rows, play)
    return report, observations


def csv_rows(observations):
    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerow(("case", "coast", "body_x", "body_camera", "body_force", "x7160", "x7161", "gap7161", "foot_x", "foot_gap"))
    for name, row in observations.items():
        body, held, foot = row["body"], row["held"], row["foot"]
        writer.writerow((name, row["coast"], body["x"], body["camera"], body["force"], row["deadline"]["x"],
                         held["x"], held["separation"], foot["x"], foot["separation"]))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--play", action="store_true")
    parser.add_argument("--csv", action="store_true")
    args = parser.parse_args()
    evidence, results = run(args.play)
    if args.csv:
        csv_rows(results)
    else:
        print(json.dumps(evidence, indent=2))
