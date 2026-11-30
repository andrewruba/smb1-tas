#!/usr/bin/env python3
"""Compare the archived E071 source-approach roots against a legal late latch."""

import argparse
from collections import Counter, defaultdict
import json
from pathlib import Path
import sys


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path[:0] = [str(ROOT / "experiments" / name) for name in (
    "E351-four-two-fast-source-recovery", "E395-four-two-early-source-archive-check",
)]
import archive

# The relaxed and exact archived controls use different helper modules.
saved_helpers = {name: sys.modules.pop(name) for name in ("scout", "model") if name in sys.modules}
try:
    import recovery
finally:
    sys.modules.update(saved_helpers)


carry, shelf = archive.carry, archive.shelf
FIRST, LAST, FIRST_ROOT, LAST_ROOT = 7135, 7160, 7142, 7147
PIXEL, CAP, CAMERA, MOUTH = recovery.PIXEL, recovery.CAP, recovery.CAMERA, recovery.MOUTH
ROOT_TRACE = "e0951a32cde1dc24a6df0a0047f16857094f2b7107cc6b22de382b8012a10aee"
SOURCE = bytes((47, 0))
RELAXED_BUDGET, WIDTH = 4_000_000, 450_000
E071 = ROOT / "experiments/E071-four-two-one-bump"
LOCAL = ROOT / "local/experiments"
CHECK_NAMES = ("j7095-h14-prep0", "j7095-h21-prep0", "j7096-h16-prep0", "j7095-h24-prep0")
LOWER = {"body-001": "j7147-both-both-h1-right", "descending-001": "j7147-left-left-h1-right",
         "lower-001": "j7153-left-right-h7-right"}


def live(ram):
    return carry.live(ram) and ram[0x750:0x752] == SOURCE and carry.camera(ram) <= CAMERA


def position(frame, state):
    x, cam, raw, moving, timer, vertical = state
    return dict(frame=frame, x=x / PIXEL, camera=cam, raw=raw, moving=moving, timer=timer,
                y=vertical[0], y_speed=vertical[1], state=vertical[-1])


def note(frame, ram):
    return position(frame, recovery.state(ram))


def stored(folder, toolchain, names=None):
    path = LOCAL / folder
    proof, hashes = archive.authenticate(path, toolchain)
    rows = defaultdict(dict)
    for name, frame, ram in carry.observed(path):
        if names is None or name in names:
            assert frame not in rows[name]
            rows[name][frame] = ram
    movies = {}
    for name in rows:
        if name == "baseline":
            movies[name] = ROOT / proof["source_movie"]
            continue
        movie = path / "candidates" / f"{name}.fm2"
        assert carry.digest(movie) == hashes[movie.name]
        movies[name] = movie
    return rows, movies, proof


def terrain(ram):
    return {(x, y): archive.tile(ram, x, y) for x in range(1280, 1409, 16) for y in range(32, 225, 16)}


def reset_bound(frame, x):
    return (x + recovery.future_reach(0, LAST - frame)) / PIXEL


def late_contacts():
    first_running_45 = 21335  # X1333.4375 before the west correction.
    west_face, first_foot = 1331 * PIXEL, 1332 * PIXEL
    rows = [dict(kind="7145 cap line west reset", frame=7145, pre_x=first_running_45 / PIXEL,
                 post_x=(first_running_45 - PIXEL) / PIXEL, terminal_bound=reset_bound(7145, first_running_45 - PIXEL))]
    for kind, threshold in (("previous right foot misses", first_foot), ("previous rising side misses", west_face)):
        greatest_incoming = threshold - 1 + CAP
        post = greatest_incoming - PIXEL
        for frame in (7146, 7147):
            rows.append(dict(kind=kind, frame=frame, pre_x=greatest_incoming / PIXEL,
                             post_x=post / PIXEL, terminal_bound=reset_bound(frame, post)))
    assert max(row["terminal_bound"] for row in rows) == 1347.4375
    assert 127 + 5 == 132 < 133
    return dict(first_foot_x=1332, first_west_side_x=1331, first_east_side_x=1342,
                shallow_y=[128, 132], deep_y=[133, 143], largest_next_y_after_air_miss=132,
                reset_bounds=rows)


def compare_pairs(rows, resolve, frames):
    counts = Counter()
    for frame in frames:
        if frame - 1 not in rows or not live(rows[frame - 1]) or not live(rows[frame]):
            continue
        shove, pipe = recovery.check_pair(rows[frame - 1], rows[frame], resolve)
        counts["verified movement pairs"] += 1
        if shove:
            counts[f"{shove:+d} correction"] += 1
        if pipe:
            counts["feet at the mouth"] += 1
    return dict(counts)


def prepare():
    toolchain = carry.load(ROOT / "toolchain.json")
    _, source_tiles, pinned = recovery.controls()
    rows, movies, proof = stored("E071/tall-pipe-001", toolchain)
    assert len(rows) == 129 and proof["trace_sha256"] == ROOT_TRACE
    definition = carry.load(E071 / "definition-tall-pipe.json")
    path = "experiments/E071-four-two-one-bump/candidates/first-pipe.fm2"
    assert proof["source_movie"] == path and proof["source_sha256"] == definition["sha256"][path]
    stock_tiles = terrain(rows[CHECK_NAMES[0]][7144])
    assert all(stock_tiles[cell] == tile for cell, tile in source_tiles.items())
    resolve = recovery.collision_model(stock_tiles)
    hands = {name: [note(frame, rows[name][frame]) for frame in range(7144, 7148)] for name in CHECK_NAMES}
    assert hands[CHECK_NAMES[0]][0]["x"] == 1330.9375
    assert hands[CHECK_NAMES[0]][1]["x"] == hands[CHECK_NAMES[2]][1]["x"] == 1332.4375
    assert hands[CHECK_NAMES[0]][1]["timer"] == 16 and hands[CHECK_NAMES[2]][1]["y"] == 144
    assert hands[CHECK_NAMES[1]][-1]["x"] == 1338.4375 and hands[CHECK_NAMES[1]][-1]["camera"] == CAMERA
    controls = {name: compare_pairs(rows[name], resolve, range(FIRST + 1, LAST_ROOT + 1)) for name in CHECK_NAMES}
    lower = {}
    for folder, name in LOWER.items():
        evidence, _, provenance = stored(f"E077/{folder}", toolchain, {name})
        sequence = evidence[name]
        lower[folder] = dict(provenance, case=name, **compare_pairs(sequence, resolve, range(7146, LAST + 1)),
                             selected=[note(frame, sequence[frame]) for frame in (7145, 7146, 7159)
                                       if frame in sequence and live(sequence[frame])])
    latched = {}
    for group in ("early", "control"):
        evidence, _, provenance = stored(f"E260/remake-{group}-001", toolchain, {"baseline"})
        latched[group] = provenance | archive.validate({group: evidence["baseline"]})[group]

    origins, ground, rejected_ground = defaultdict(dict), Counter(), Counter()
    old_low, observed, unsupported = [], 0, []
    for name, history in rows.items():
        for frame, ram in history.items():
            if not FIRST <= frame <= LAST_ROOT or not live(ram):
                continue
            observed += 1
            if ram[0x1D] == 0:
                ground[ram[0xCE]] += 1
                if frame < FIRST_ROOT and ram[0xCE] >= 144:
                    old_low.append(dict(note(frame, ram), origin=name))
            x, speed = carry.x16(ram), carry.signed(ram[0x57])
            if frame < FIRST_ROOT:
                continue
            if x + recovery.future_reach(max(0, speed), LAST - frame) < MOUTH:
                if ram[0x1D] == 0:
                    rejected_ground[ram[0xCE]] += 1
                continue
            if any(ram[addr] for addr in (0x704, 0x3A1, 0x70E, 0x716, 0x723, 0x747)) or ram[0x754] != 1:
                unsupported.append(dict(frame=frame, origin=name, reason="unsupported gameplay mode"))
                continue
            assert terrain(ram) == stock_tiles
            exact = shelf.observed(ram)
            record = (str(movies[name].relative_to(ROOT)), frame, ram)
            origins[frame].setdefault(exact, record)
    assert observed == 365 and ground == Counter({64: 11, 112: 6, 128: 24, 144: 8}) and not old_low
    assert not unsupported
    checked = dict(e071=proof, live_rows=observed, grounded=dict(sorted(ground.items())), earlier_lower_launches=old_low,
                   reference=hands, e071_controls=controls, e077=lower, pinned_e320=pinned, pinned_e260=latched,
                   distinct_origins={f: len(states) for f, states in sorted(origins.items())},
                   ground_rejected_by_pace=dict(sorted(rejected_ground.items())), unsupported=unsupported)
    return origins, stock_tiles, checked


def approach_camera(x, incoming, camera, timer):
    delta = incoming // PIXEL - x // PIXEL
    offset = x // PIXEL - camera
    if delta > 0 and timer <= 1 and offset >= 80:
        camera += delta if offset >= 112 else max(1, delta - 1)
    return camera, delta


def safe_descent(camera, delta, timer):
    added = max(0, delta) * (48 - max(0, timer - 1))
    return camera + added <= CAMERA


def optimistic(origins, tiles):
    resolve = recovery.collision_model(tiles)
    entries = {frame: {recovery.state(ram): (origin, f) for origin, f, ram in states.values()}
               for frame, states in origins.items()}
    active, counts, layers = {}, Counter(), []
    closest, advance_limit, passes = None, None, []
    unheld_corrections = Counter()
    for frame in range(FIRST_ROOT + 1, LAST + 1):
        for state, origin in entries.get(frame - 1, {}).items():
            active.setdefault(state, origin)
        following, remaining = {}, LAST - frame
        for (x, camera, raw, moving, timer, vertical), origin in active.items():
            next_timer = max(0, timer - 1)
            for speed in recovery.horizontal_options(raw):
                incoming = x + speed
                next_camera, delta = approach_camera(x, incoming, camera, timer)
                if next_camera > CAMERA:
                    counts["camera"] += 1
                    continue
                for sample in recovery.vertical_options(vertical):
                    # Either residual direction is allowed when the update has no raw movement.
                    directions = (1,) if speed > 0 else (2,) if speed < 0 else (1, 2)
                    for direction in directions:
                        if counts["advances"] >= RELAXED_BUDGET:
                            advance_limit = dict(frame=frame, reason="advance limit")
                            break
                        counts["advances"] += 1
                        shove, new_vertical, pipe, _ = resolve(incoming, speed, direction, sample)
                        if shove and not next_timer:
                            unheld_corrections[frame, "east" if shove > 0 else "west"] += 1
                        if new_vertical[-1] == 0 and new_vertical[0] == 128:
                            candidate = dict(frame=frame, x=incoming / PIXEL, camera=next_camera, saved_scroll=delta,
                                             raw=speed, timer=next_timer, source=origin[0], start=origin[1])
                            if closest is None or (candidate["x"], -next_camera) > (closest["x"], -closest["camera"]):
                                closest = candidate
                        if pipe and safe_descent(next_camera, delta, next_timer):
                            passes.append(dict(frame=frame, x=incoming / PIXEL, camera=next_camera,
                                               saved_scroll=delta, source=origin[0], start=origin[1]))
                        new_x = incoming + shove * PIXEL
                        new_raw = 0 if shove else speed
                        if remaining and new_x + recovery.future_reach(max(0, new_raw), remaining) >= MOUTH:
                            following.setdefault((new_x, next_camera, new_raw, direction, 16 if shove else next_timer,
                                                  new_vertical), origin)
                            if len(following) > WIDTH:
                                advance_limit = dict(frame=frame, reason="layer limit")
                                break
                        else:
                            counts["below pace"] += 1
                    if advance_limit:
                        break
                if advance_limit:
                    break
            if advance_limit:
                break
        layers.append(dict(frame=frame, states=len(following), advances=counts["advances"]))
        if advance_limit:
            break
        active = following
    return dict(counts=dict(counts), layers=layers, closest_top=closest, qualifying=len(passes),
                example=passes[0] if passes else None, interrupted=advance_limit,
                unheld_corrections=[dict(frame=frame, direction=direction, count=count)
                                    for (frame, direction), count in sorted(unheld_corrections.items())])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("check", "screen"))
    args = parser.parse_args()
    roots, tiles, proof = prepare()
    report = dict(archive=proof, first_contact=late_contacts())
    if args.stage == "screen":
        report["relaxed"] = optimistic(roots, tiles)
    print(json.dumps(report, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
