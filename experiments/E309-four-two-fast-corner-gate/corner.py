#!/usr/bin/env python3
"""Check the exact stock 4-2 corner approach from observed ground preparations."""

import argparse
from collections import Counter, defaultdict
from dataclasses import replace
from itertools import product
import json
from pathlib import Path
import sys


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "experiments/E214-four-two-held-camera-hop"))
import hold


E122 = ROOT / "experiments/E122-four-two-facing-clip-exit/candidates"
SOURCE = E122 / "phase3-approach.fm2"
WIDER = E122 / "wider-approach.fm2"
ARCHIVE = ROOT / "local/experiments/E122"
OUT = ROOT / "local/experiments/E309"
SOURCE_SHA = "342e374c143dfa8c57dd7c23220b49261f54c5f84de87c5a64f53d03964cd50c"
ROOT_FRAME, PREPARED, CONTACT, FLOOR = 6770, 6772, 6789, 6796
LAUNCH, A_END = 6773, 6783
GROUND_MASKS = (0, 1, 2, 3, 64, 65, 66, 67)
MAX_ADVANCES, MAX_LAYER = 15_000_000, 500_000
MAX_CAMERA, MIN_DEEP = 361, 7580
NATIVE = OUT / "roots-001"


def load(path):
    return json.loads(path.read_text())


def pinned(folder, movie, first, last):
    report = load(folder / "validation.json")
    toolchain = load(ROOT / "toolchain.json")
    trace = folder / "trace.csv"
    assert report["status"] == "complete"
    assert report["hashes"]["movie"] == hold.digest(movie)
    assert report["hashes"]["emulator"] == toolchain["fceux"]["binary_sha256"]
    assert report["hashes"]["rom"] == toolchain["baseline"]["rom_file_sha256"]
    assert report["trace_sha256"] == hold.digest(trace)
    rows = {int(row["frame"]): bytes.fromhex(row["ram_hex"]) for row in hold.rows(trace)
            if first <= int(row["frame"]) <= last}
    assert list(rows) == list(range(first, last + 1))
    return rows


def make_job():
    assert hold.digest(SOURCE) == SOURCE_SHA
    motions = []
    for first, second in product(GROUND_MASKS, repeat=2):
        edits = [{"frame": frame, "length": 1, "buttons": hold.contact.fm2_pad(pad)}
                 for frame, pad in ((ROOT_FRAME + 1, first), (PREPARED, second))]
        motions.append({"id": f"prep-{first:02x}-{second:02x}", "edits": edits})
    ceiling = ROOT_FRAME + (len(motions) + 2) * (LAUNCH - ROOT_FRAME)
    assert ceiling <= 7000
    job = dict(schema_version=2, branch_frame=ROOT_FRAME, end_frame=LAUNCH,
               trials=motions, references={}, continuations=[],
               milestones=[dict(id="launch", kind="diagnostic", start_frame=LAUNCH, end_frame=LAUNCH,
                                when={"0x000e": 8})],
               trace_windows=[dict(start_frame=ROOT_FRAME, end_frame=LAUNCH)],
               limits=dict(max_episodes=len(motions) + 1, max_emulated_frames=ceiling))
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "roots.json").write_text(json.dumps(job, indent=2) + "\n")
    return {"controller_histories": len(motions), "maximum_advances": ceiling}


def state(ram):
    return hold.contact.physics.extract(ram), hold.camera(ram)


def native_roots(source, tiles):
    manifest_path, trace = NATIVE / "run.json", NATIVE / "trace.csv"
    report = load(manifest_path)
    assert report["status"] == "complete" and report["counters"]["control_replays"] == 1
    assert report["outputs_sha256"][trace.name] == hold.digest(trace)
    histories = defaultdict(dict)
    for row in hold.rows(trace):
        histories[row["episode_id"]][int(row["frame"])] = bytes.fromhex(row["ram_hex"])
    assert len(histories) == 65 and histories["baseline"] == {f: source[f] for f in range(ROOT_FRAME, LAUNCH + 1)}
    _, _, _, source_inputs = hold.h.read_movie(SOURCE)
    roots = {}
    matching_launch = 0
    for name, samples in histories.items():
        assert samples[ROOT_FRAME] == source[ROOT_FRAME]
        ram = samples[PREPARED]
        pose, camera = state(ram)
        if (ram[0xCE], ram[0x1D], ram[0x490], ram[0x0E], ram[0x704], ram[0x723], ram[0x785]) != (
                176, 0, 255, 8, 0, 0, 0) or pose.speed <= 0 or pose.cache < 25:
            continue
        assert (ram[0x755], ram[0x3A1]) == (pose.x16 // 16 - camera, 0)
        assert terrain(ram) == tiles
        jump = samples[LAUNCH]
        vertical_fields = (0xCE, 0x9F, 0x416, 0x433, 0x709, 0x70A)
        assert all(jump[addr] == source[LAUNCH][addr] for addr in vertical_fields)
        matching_launch += 1
        movie = NATIVE / "candidates" / f"{name}.fm2"
        assert report["candidate_sha256"][movie.name] == hold.digest(movie)
        _, _, _, inputs = hold.h.read_movie(movie)
        assert inputs[:ROOT_FRAME] == source_inputs[:ROOT_FRAME]
        assert inputs[PREPARED:] == source_inputs[PREPARED:]
        assert all(inputs[f - 1][::2] == source_inputs[f - 1][::2] for f in (6771, 6772))
        roots.setdefault((pose, camera), (name, movie))
        if name == "prep-40-40":
            assert (pose.x16, pose.speed, pose.cache, pose.force, pose.facing) == (7006, 38, 38, 100, 1)
            roots[pose, camera] = (name, movie)
        if name == "prep-41-41":
            assert (pose.x16, pose.speed, pose.force, pose.facing) == (7009, 40, 204, 1)
    assert roots
    return roots, matching_launch, report["outputs_sha256"][trace.name]


def terrain(ram):
    result = {}
    for x, y in product(range(416, 497, 16), range(112, 209, 16)):
        column = x // 16 % 32
        base = 0x500 if column < 16 else 0x5D0
        result[x, y] = ram[base + column % 16 + y - 32]
    return result


def collision_tiles(sources):
    tiles = terrain(sources[0][PREPARED])
    assert all(terrain(ram) == tiles for observations in sources for frame, ram in observations.items()
               if frame >= PREPARED)
    return tiles


def probes(tiles, x16, y, raw_y):
    x = x16 // 16

    def tile(dx, dy):
        return tiles[(x + dx) & ~15, (y + dy) & ~15]

    if raw_y >= 128 and y % 16 >= 4 and tile(8, 18):
        return "head"
    if raw_y < 128 and (tile(3, 32) or tile(12, 32)):
        return "foot"
    if tile(2, 24):
        return "left"
    if tile(13, 24):
        return "right"
    return "clear"


def move(before, pad, frame):
    pose, camera = before
    if frame == LAUNCH:
        pose = replace(pose, state=1)
    after = hold.contact.motion(pose, pad)
    # ScrollHandler uses the previously rendered relative X, before the
    # background collision on this update can move Mario or set the timer.
    relative_x = pose.x16 // 16 - camera
    moved = after.x16 // 16 - pose.x16 // 16
    assert relative_x >= 80
    if moved > 0:
        camera += moved if relative_x >= 112 else max(1, moved - 1)
    return after, camera


def validate_control(rows, tiles):
    before = state(rows[PREPARED])
    precontact = None
    for frame in range(LAUNCH, CONTACT + 1):
        raw = rows[frame]
        assert bool(raw[0x6FC] & 128) == (frame <= A_END)
        assert raw[0x723] == raw[0x3A1] == 0
        pose, camera = move(before, raw[0x6FC], frame)
        hit = probes(tiles, pose.x16, raw[0xCE], raw[0x9F])
        if frame == CONTACT:
            assert hit == "foot" and raw[0xCE] % 16 >= 5
            precontact = pose.x16
            pose = replace(pose, x16=pose.x16 - 16, speed=0, collision=254)
        else:
            assert hit in ("clear", "left") and raw[0x785] == 0, (frame, hit, pose.x16 / 16, raw[0xCE])
            pose = replace(pose, collision=253 if hit == "left" else 255)
            assert raw[0x755] == pose.x16 // 16 - camera
        before = (pose, camera)
        assert before == state(raw), (frame, before, state(raw))
    return {"updates": CONTACT - PREPARED, "precontact_x": precontact / 16, "camera": before[1]}


def describe(state, path):
    pose, camera = state
    name, movie, pads = path
    return {"preparation": name, "movie": str(movie.relative_to(ROOT)),
            "x": pose.x16 / 16, "camera": camera, "raw_speed": pose.speed,
            "force": pose.force, "cached_speed": pose.cache, "facing": pose.facing,
            "running_timer": pose.timer, "directions": list(pads)}


def rank(roots, tiles, vertical):
    active = {key: (name, movie, b"") for key, (name, movie) in roots.items()}
    hits = {}
    advances = 0
    layers = []
    for frame in range(LAUNCH, CONTACT + 1):
        following = {}
        right_rejections = Counter()
        y, raw_y = vertical[frame]
        buttons = 64 | (128 if frame <= A_END else 0)
        for previous, (name, movie, masks) in active.items():
            for direction in range(4):
                assert advances < MAX_ADVANCES
                advances += 1
                state = move(previous, buttons | direction, frame)
                pose, camera = state
                if pose.speed <= 0 or camera > MAX_CAMERA:
                    if pose.facing == 1:
                        reason = "nonpositive_speed" if pose.speed <= 0 else "camera_east"
                        right_rejections[reason] += 1
                    continue
                hit = probes(tiles, pose.x16, y, raw_y)
                if frame < CONTACT and hit in ("clear", "left"):
                    next_state = replace(pose, collision=253 if hit == "left" else 255), camera
                    following.setdefault(next_state, (name, movie, masks + bytes((direction,))))
                elif frame == CONTACT and hit == "foot" and y % 16 >= 5:
                    hits.setdefault(state, (name, movie, masks + bytes((direction,))))
                elif pose.facing == 1:
                    right_rejections[hit] += 1
        assert len(following) <= MAX_LAYER and len(hits) <= MAX_LAYER
        layers.append({"frame": frame, "live": len(following), "contacts": len(hits), "advances": advances,
                       "right_facing_live": sum(pose.facing == 1 for pose, _ in following),
                       "right_facing_rejections": dict(sorted(right_rejections.items()))})
        active = following

    ranked = sorted(hits, key=lambda pair: (-pair[0].x16, pair[1], -pair[0].speed, pair[0].force))
    qualifying = [item for item in ranked if item[0].x16 >= MIN_DEEP]
    leaders = {}
    for item in ranked:
        leaders.setdefault(item[0].facing, describe(item, hits[item]))
    tied = [pose for pose, _ in ranked if pose.x16 == MIN_DEEP - 1]
    return {"advances": advances, "contacts": len(hits), "qualifying_contacts": len(qualifying),
            "layers": layers, "leading_by_facing": leaders,
            "wider_position_ties": {"states": len(tied), "forces": sorted({pose.force for pose in tied})},
            "selected": [describe(item, hits[item]) for item in qualifying[:2]]}


def screen():
    source = pinned(ARCHIVE / "fceux-phase3-approach-001", SOURCE, ROOT_FRAME, CONTACT)
    wider = pinned(ARCHIVE / "fceux-ranked-approach-001", WIDER, PREPARED, CONTACT)
    tiles = collision_tiles((source, wider))
    controls = {label: validate_control(rows, tiles) for label, rows in (("phase3", source), ("wider", wider))}
    assert controls["wider"]["precontact_x"] == 473.6875
    vertical = {f: (source[f][0xCE], source[f][0x9F]) for f in range(LAUNCH, CONTACT + 1)}
    assert all((wider[f][0xCE], wider[f][0x9F]) == pair for f, pair in vertical.items())
    roots, matching_launch, trace_hash = native_roots(source, tiles)
    return {"controls": controls, "native_trace_sha256": trace_hash,
            "native_launches_matching": matching_launch,
            "roots": [describe(key, (*line, b"")) for key, line in roots.items()],
            "screen": rank(roots, tiles, vertical)}


def export():
    report = load(OUT / "screen.json")
    _, _, _, wider_inputs = hold.h.read_movie(WIDER)
    exported = []
    for number, candidate in enumerate(report["screen"]["selected"], 1):
        _, lines, indexes, parent_inputs = hold.h.read_movie(ROOT / candidate["movie"])
        masks = [direction | 64 | (128 if frame <= A_END else 0)
                 for frame, direction in enumerate(candidate["directions"], LAUNCH)]
        assert len(masks) == CONTACT - LAUNCH + 1
        for frame in range(CONTACT + 1, FLOOR + 1):
            assert parent_inputs[frame - 1][::2] == wider_inputs[frame - 1][::2]
            masks.append(wider_inputs[frame - 1][1])
        edits = [{"frame": frame, "length": 1, "buttons": hold.contact.fm2_pad(mask)}
                 for frame, mask in enumerate(masks, LAUNCH)]
        path = OUT / f"corner-{number}.fm2"
        path.write_bytes(hold.h.edited_movie(lines, indexes, {"edits": edits}))
        exported.append({"candidate": str(path.relative_to(ROOT)), "sha256": hold.digest(path)})
    return exported


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("prepare", "screen", "export"))
    stage = parser.parse_args().stage
    if stage == "prepare":
        report = make_job()
    elif stage == "screen":
        report = screen()
        (OUT / "screen.json").write_text(json.dumps(report, indent=2) + "\n")
    else:
        report = export()
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
