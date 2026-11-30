#!/usr/bin/env python3
"""Reach the wide 4-2 source foot by ordinary NES controller input."""

import csv
from importlib.util import module_from_spec, spec_from_file_location
from itertools import product
import json
import os
from pathlib import Path
import subprocess
import sys


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
LOCAL = ROOT / "local/experiments"
OUT = LOCAL / "E529"
WIDE = HERE.parent / "E435-four-two-wider-source-latch"
MOVIE = WIDE / "candidates/wider-latch.fm2"
WITNESS = HERE / "candidates/wide-miss-east-correction.fm2"
START, FOOT, CONTACT, END = 7143, 7151, 7152, 7176
PIXEL = 16
FOOT_X, MOUTH = 1332*PIXEL, 1348*PIXEL
MASKS = tuple(lr | b for lr, b in product(range(4), (0, 64)))
SOURCE = HERE.parent / "E222-four-two-post-bridge-stop/audit.py"
VERIFY = HERE.parent / "E105-eight-four-nearer-fish/verify.py"
sys.path.insert(0, str(HERE.parent / "E320-four-two-fast-release-source"))
import carry


def module(name, path):
    spec = spec_from_file_location(name, path)
    result = module_from_spec(spec)
    spec.loader.exec_module(result)
    return result


entry = module("e529_entry", HERE.parent / "E210-four-two-airborne-source-entry/entry.py")
audit = module("e529_audit", SOURCE)


def gravity():
    saved_path = sys.path[:]
    previous = sys.modules.pop("model", None)
    try:
        return module("e529_gravity", HERE.parent / "E146-four-two-warp-opening-jumps/opening.py")
    finally:
        sys.path[:] = saved_path
        sys.modules.pop("model", None)
        if previous is not None:
            sys.modules["model"] = previous


def controls():
    e286 = HERE.parent / "E286-four-two-airborne-clip-recovery/candidates/wider-shelf-force.fm2"
    earlier, earlier_sha = carry.pin_samples(e286, LOCAL / "E288/wide")
    wide, wide_sha = carry.pin_samples(MOVIE, LOCAL / "E435/fceux-wider")
    saved = carry.load(WIDE / "evidence.json")["observations"]["wider"]
    assert (carry.digest(MOVIE), wide_sha) == (saved["movie_sha256"], saved["trace_sha256"])
    assert carry.fm2.read_movie(MOVIE)[3][:7149] == carry.fm2.read_movie(e286)[3][:7149]
    assert earlier[7149] == wide[7149]
    assert all(carry.digest(audit.GAME_DIR / file) == sha for file, sha in audit.GAME_SOURCE.items())
    rows = earlier | wide
    assert all((rows[f][0x1D], rows[f][0x9F], rows[f][0x490], rows[f][0x785]) == (1, 4, 255, 0)
               for f in range(START, FOOT))
    assert (carry.x16(rows[START]), rows[START][0xCE], rows[FOOT][0x1D], rows[FOOT][0xCE]) == (21008, 98, 0, 128)
    assert (audit.tile(rows[FOOT], 1344, 160), audit.tile(rows[FOOT], 1360, 160)) == (0x10, 0x11)
    assert all(audit.tile(rows[FOOT], x, y) == 0 for x, y in product(range(1312, 1377, 16), range(48, 160, 16)))
    for f in range(START+1, FOOT+1):
        predicted = entry.step(entry.movement(rows[f-1]), *entry.input_class(rows[f][0x6FC], False, False))
        assert predicted == entry.movement(rows[f]) and carry.x16(rows[f]) - carry.x16(rows[f-1]) == predicted[0]
    return rows, dict(movie_sha256=carry.digest(MOVIE), trace_sha256=wide_sha, inherited_trace_sha256=earlier_sha,
                      inherited_movie_sha256=carry.digest(e286), exact_air_steps=FOOT-START,
                      start=carry.pose(START, rows[START]), shallow=carry.pose(FOOT, rows[FOOT]))


def keep(frontier, state, path):
    older = frontier.get(state)
    if older is None or path < older:
        frontier[state] = path


def scout(rows):
    states = {(carry.x16(rows[START]), entry.movement(rows[START])): (0, ())}
    sizes, checks = [], 0
    for f in range(START+1, FOOT+1):
        following = {}
        for (x, motion), (changes, path) in states.items():
            for mask in MASKS:
                after = entry.step(motion, *entry.input_class(mask, False, False))
                checks += 1
                assert after[0] > 0
                keep(following, (x + after[0], after), (changes + (mask != rows[f][0x6FC]), path + (mask,)))
        states = following
        sizes.append(len(states))
        assert len(states) <= 40_000 and checks <= 300_000
    missed = {key: path for key, path in states.items() if key[0] < FOOT_X}
    hits = {key: path for key, path in states.items() if key[0] >= FOOT_X}
    rank_miss = lambda key: (-key[0], -key[1][0], *missed[key])
    rank_hit = lambda key: (key[0], -key[1][0], *hits[key])
    miss, hit = min(missed, key=rank_miss), min(hits, key=rank_hit)
    next_move = entry.step(miss[1], *entry.input_class(65, False, False))
    assert miss[0] + next_move[0] >= FOOT_X and next_move[0] > 0
    best_reset = max(x + entry.step(motion, *entry.input_class(mask, False, False))[0] - PIXEL
                     for x, motion in missed for mask in MASKS)
    assert best_reset == miss[0]+next_move[0]-PIXEL
    report = dict(states=sizes, transitions=checks, misses=len(missed), hits=len(hits), highest_miss_x16=miss[0],
                  closest_shallow_x16=hit[0], predicted_west_reset_x16=best_reset,
                  next_step_checks=len(missed)*len(MASKS),
                  miss_motion=miss[1], shallow_motion=hit[1])
    return report, missed[miss][1], hits[hit][1]


def optimistic_recovery(velocity, frames):
    if not frames:
        return 0
    step = min(40, velocity + 2)
    ordinary = step + optimistic_recovery(step, frames - 1)
    if frames == 1:
        return ordinary
    return max(ordinary, PIXEL + optimistic_recovery(0, frames - 1))


def rehop_limits():
    physics = gravity()
    limits = {}
    for cache in (0, 16, 25):
        best = []
        for hold in range(1, 33):
            phase = (128, *physics.leap(cache)[1:])
            for update in range(1, 64):
                phase = physics.fall(phase, update <= hold)
                if phase[0] >= 128 and phase[1] >= 0:
                    best.append((update, hold, phase[0]))
                    break
        assert len(best) == 32
        updates, hold, y = min(best)
        limits[cache] = dict(updates=updates, hold=hold, return_y=y, earliest_frame=FOOT+updates)
    assert min(row["earliest_frame"] for row in limits.values()) > 7160
    return limits


def mask_text(mask):
    return "".join(button if mask & bit else "." for button, bit in zip("RLDUTSBA", (1, 2, 4, 8, 16, 32, 64, 128)))


def render(label, changes):
    _, lines, index, base = carry.fm2.read_movie(MOVIE)
    edits = [dict(frame=f, length=1, buttons=mask_text(mask)) for f, mask in changes.items()]
    data = carry.fm2.edited_movie(lines, index, {"edits": edits})
    OUT.mkdir(parents=True, exist_ok=True)
    movie = OUT / f"{label}.fm2"
    if movie.exists():
        assert movie.read_bytes() == data
    else:
        movie.write_bytes(data)
    grown = carry.fm2.read_movie(movie)[3]
    assert len(base) == len(grown) and all((a[0], a[2]) == (b[0], b[2]) for a, b in zip(base, grown))
    return movie


def replay(label, movie):
    archive = OUT / ("fceux-" + label)
    if not archive.exists():
        opts = dict(os.environ, QT_QPA_PLATFORM="offscreen", SDL_VIDEODRIVER="dummy")
        subprocess.run([sys.executable, "-B", str(VERIFY), "--movie", str(movie), "--out", str(archive),
                        "--start", str(START), "--end", str(END)], cwd=ROOT, env=opts, check=True, stdout=sys.stderr)
    rows, sha = carry.pin_samples(movie, archive)
    return rows, dict(movie_sha256=carry.digest(movie), trace_sha256=sha)


def pinned_hooks():
    archive = OUT / "fceux-east"
    inspected = {}
    with (archive / "hooks.csv").open(newline="") as stream:
        for row in csv.DictReader(stream):
            f = int(row["frame"])
            if f in (7151, 7152, 7153) and row["site"] in ("foot_check", "ground_land", "impede"):
                inspected.setdefault(f, []).append(row)
    assert sorted(inspected) == [7152, 7153]
    assert all([row["site"] for row in probes] == ["foot_check", "impede"] for probes in inspected.values())
    assert [(inspected[f][1]["s0"], inspected[f][1]["s4"]) for f in (7152, 7153)] == [("1", "6"), ("2", "10")]
    assert carry.digest(WITNESS) == carry.digest(OUT / "east.fm2")
    return {f: {key: int(inspected[f][1][key]) for key in ("s0", "s4", "speed", "y")} for f in inspected}


def check_rehop(rows):
    physics = gravity()
    phase = (128, *physics.leap(rows[FOOT][0x700])[1:])
    for f in range(CONTACT, 7161):
        phase = physics.fall(phase, f == CONTACT)
        state = rows[f]
        assert (state[0xCE], carry.signed(state[0x9F]), state[0x433], state[0x416]) == phase[:4]
    return 7160-CONTACT+1


def run():
    rows, proof = controls()
    air, miss, hit = scout(rows)
    rehop = rehop_limits()
    last_contact_x = FOOT_X - 1 + 40 - PIXEL
    bound = last_contact_x + optimistic_recovery(0, 7160-CONTACT)
    assert bound < MOUTH
    later_run = {f: 65 for f in range(CONTACT, END+1)}
    recipes = {
        "miss": dict(zip(range(START+1, FOOT+1), miss)) | later_run,
        "east": dict(zip(range(START+1, FOOT+1), miss)) | later_run | {7153: 66},
        "shallow": dict(zip(range(START+1, FOOT+1), hit)) | later_run,
        "rehop": later_run | {7152: 193},
    }
    assert len(recipes)*END <= 29_000
    results = {}
    for label, changes in recipes.items():
        tape = render(label, changes)
        actual, digest = replay(label, tape)
        assert actual[START] == rows[START]
        if label in ("miss", "east"):
            assert carry.x16(actual[FOOT]) == air["highest_miss_x16"] and actual[FOOT][0x1D] != 0
            assert (carry.x16(actual[CONTACT]), actual[CONTACT][0xCE], actual[CONTACT][0x57], actual[CONTACT][0x785]) == (
                air["predicted_west_reset_x16"], 134, 0, 16)
        if label == "shallow":
            assert (carry.x16(actual[FOOT]), actual[FOOT][0x1D]) == (air["closest_shallow_x16"], 0)
        if label == "rehop":
            rehop["matching_native_vertical_updates"] = check_rehop(actual)
        contacts = [f for f in range(FOOT, 7161) if actual[f][0x785] == 16]
        qualifying = [f for f in range(FOOT, 7161) if carry.x16(actual[f]) >= MOUTH and carry.camera(actual[f]) <= 1216
                      and actual[f][0x750:0x752] == b"\x2f\x00" and actual[f][0x1D] == 0 and actual[f][0xCE] == 128
                      and not actual[f][0x6FF]]
        assert not qualifying, "Check effective Down from the observed qualifying geometry."
        results[label] = digest | dict(contacts=contacts, points=[carry.pose(f, actual[f]) for f in (7151, 7152, 7153, 7160, END)])
    return dict(control=proof, exact_air=air, initial_reset_bound_x16=bound, rehop_limits=rehop,
                original_start_hooks=pinned_hooks(),
                trials=results, edits={name: {f: mask_text(v) for f, v in pads.items() if f <= 7153} for name, pads in recipes.items()})


if __name__ == "__main__":
    print(json.dumps(run(), indent=2))
