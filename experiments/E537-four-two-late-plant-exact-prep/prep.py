#!/usr/bin/env python3
"""Check exact late tall-plant launch inputs in stock NES 4-2."""

from collections import Counter
from importlib.util import module_from_spec, spec_from_file_location
from itertools import product
import json
from pathlib import Path
import sys


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
LOCAL = ROOT / "local/experiments"
OUT = LOCAL / "E537"
E485 = HERE.parent / "E485-four-two-near-pipe-direct-rehop"
E533 = HERE.parent / "E533-four-two-later-tall-plant-clearance"
MOVIE = E485 / "candidates/direct-near-to-tall.fm2"
WITNESS = HERE / "candidates/late-plant-boundary-down.fm2"
FIRST, CHECK, CLEAR, PACE, LAST = 7110, 7115, 7128, 7146, 7160
PIXEL, ACTOR_LIMIT = 16, 1246*16
MASKS = tuple(lr | b for lr, b in product(range(4), (0, 64)))
sys.path.insert(0, str(HERE.parent / "E320-four-two-fast-release-source"))
import carry


def module(name, path):
    spec = spec_from_file_location(name, HERE.parent / path)
    result = module_from_spec(spec)
    spec.loader.exec_module(result)
    return result


entry = module("e537_entry", "E210-four-two-airborne-source-entry/entry.py")
audit = module("e537_audit", "E222-four-two-post-bridge-stop/audit.py")
carry.OUT = OUT


def archive(name, sha):
    folder = LOCAL / "E533" / name
    run = carry.load(folder / "run.json")
    assert run["status"] == "complete" and carry.digest(folder / "trace.csv") == sha
    assert sha == run["outputs_sha256"]["trace.csv"]
    rows = {}
    for label, f, ram in carry.observed(folder):
        rows.setdefault(label, {})[f] = ram
    return rows


def controls():
    root = carry.load(E485 / "evidence.json")["witness"]
    rows, sha = carry.pin_samples(MOVIE, LOCAL / "E485/fceux-direct-minimal")
    assert (carry.digest(MOVIE), sha) == (root["movie_sha256"], root["trace_sha256"])
    assert all(carry.digest(audit.GAME_DIR / file) == sha256 for file, sha256 in audit.GAME_SOURCE.items())
    assert (carry.x16(rows[FIRST]), rows[FIRST][0xCE], rows[FIRST][0x1D], rows[FIRST][0x57]) == (19801, 64, 0, 40)
    data = carry.load(E533 / "evidence.json")
    prior = archive("prepare", data["preparation"]["receipt"]["trace_sha256"])
    earlier = archive("carry", data["carry"]["receipt"]["trace_sha256"])
    assert all(ram == rows[f] for f, ram in earlier.pop("baseline").items())
    assert all(ram == rows[f] for f, ram in prior.pop("baseline").items())
    plant = data["pinned"]["plant_boxes"][str(CHECK)]
    p = earlier[data["selected"]][CHECK]
    assert carry.camera(p)+plant["plant"][0] == 1259
    assert carry.camera(p)+plant["player"][2] == carry.x16(p)//PIXEL + 13
    assert p[0x09] & 1 == 0
    maximum = max(carry.x16(samples[PACE]) for samples in earlier.values() if carry.live(samples[PACE]))
    assert maximum == 21142
    return rows, prior, earlier, maximum, dict(parent_movie_sha256=root["movie_sha256"], parent_trace_sha256=sha,
           prior_prepare_sha256=data["preparation"]["receipt"]["trace_sha256"], prior_carry_sha256=data["carry"]["receipt"]["trace_sha256"],
           plant_left_edge=1259, player_right_offset=13, earliest_checked=CHECK, strongest_prior_7146_x16=maximum)


def step(motion, mask, ground):
    return entry.step(motion, *entry.input_class(mask, ground, ground))


def compare_prior(prior, after, control):
    checks, live_running = 0, 0
    for name, samples in prior.items():
        start = int(name.split("-")[1])
        x, motion = carry.x16(control[FIRST]), entry.movement(control[FIRST])
        running = False
        for f in range(FIRST+1, CHECK+1):
            if f == start:
                running = motion[2] >= 25
            motion = step(motion, samples[f][0x6FC], f < start)
            x += motion[0]
            if carry.live(samples[f]):
                assert (carry.x16(samples[f]), entry.movement(samples[f])) == (x, motion)
                checks += 1
            if f == CHECK and running:
                assert carry.live(samples[f]) == (x < ACTOR_LIMIT)
                live_running += int(carry.live(samples[f]))
    assert live_running == 20
    continues = 0
    for samples in after.values():
        for f in range(CHECK+1, CLEAR+1):
            current = samples[f]
            assert carry.live(current) and samples[f-1][0x1D] == 1 and current[0x1D] == 1
            predicted = step(entry.movement(samples[f-1]), current[0x6FC], False)
            assert predicted == entry.movement(current)
            assert carry.x16(current)-carry.x16(samples[f-1]) == predicted[0]
            continues += 1
    return dict(precheck_updates=checks, existing_running_clearances=live_running, checked_postplant_air_updates=continues)


def fast_tail(x, motion):
    for _ in range(CHECK+1, CLEAR+1):
        motion = step(motion, 65, False)
        x += motion[0]
    return x, motion


def frame_paths(launch, control):
    states = {(carry.x16(control[FIRST]), entry.movement(control[FIRST])): ()}
    layers, checks = [], 0
    for f in range(FIRST+1, CHECK+1):
        following = {}
        for (x, motion), masks in states.items():
            if f == launch and motion[2] < 25:
                continue
            for mask in MASKS:
                nxt = step(motion, mask, f < launch)
                checks += 1
                assert nxt[0] > 0
                following.setdefault((x+nxt[0], nxt), masks + (mask,))
        assert len(following) <= 60_000
        states = following
        layers.append(len(states))
    eligible = [(fast_tail(x, motion), x, motion, masks) for (x, motion), masks in states.items() if x < ACTOR_LIMIT]
    eligible.sort(key=lambda p: (-p[0][0], -p[0][1][0], -p[1], p[-1]))
    unique = {}
    for p in eligible:
        unique.setdefault(p[0], p)
    return list(unique.values())[:2], dict(states=layers, checks=checks, safe_before_plant=len(eligible))


def button_string(mask):
    return "".join(button if mask & bit else "." for button, bit in zip("RLDUTSBA", (1, 2, 4, 8, 16, 32, 64, 128)))


def recipes(chosen):
    cases, lookups = [], {}
    for f, picks in chosen.items():
        for index, choice in enumerate(picks, 1):
            (finish_x, finish_motion), _, _, prefix = choice
            for hold in (5, 7, 8, 9, 11, 13, 19):
                name = f"launch{f}-p{index}-a{hold}"
                through_check = tuple(button_string(mask | (128 if f <= t < f+hold else 0))
                                      for t, mask in enumerate(prefix, FIRST+1))
                tail = tuple("R.....BA" if t < f+hold else carry.RIGHT for t in range(CHECK+1, LAST+1))
                cases.append((name, through_check+tail))
                lookups[name] = (finish_x, finish_motion)
    return cases, lookups


def carry_native(cases, control, lookups):
    job = carry.job_for(MOVIE, FIRST, LAST, cases, ((FIRST, LAST),))
    assert len(job["trials"]) <= 28 and job["limits"]["max_emulated_frames"] <= 9000
    data, receipt = carry.batch("carry", MOVIE, job, True)
    assert data.pop("baseline") == {f: control[f] for f in range(FIRST, LAST+1)}
    for name, samples in data.items():
        r = samples[CLEAR]
        assert carry.live(r) and r[0x1D] == 1
        assert (carry.x16(r), entry.movement(r)) == lookups[name]
    receipt.pop("candidates")
    return data, receipt


def inspect(data, old_pace):
    stops, shallow = [], []
    for trial, samples in data.items():
        for f, r in samples.items():
            if f < PACE or not carry.live(r) or carry.camera(r) > 1216 or r[0x750:0x752] != b"\x2f\x00":
                continue
            if r[0x785] == 16 and not samples[f-1][0x785] and not r[0x57]:
                stops.append((f, trial, r))
            if r[0xCE] == 128 and r[0x1D] == 0 and carry.x16(r) >= 1332*16:
                shallow.append((f, trial, r))
                assert carry.x16(r) < 1348*16, "Test actual Down and descent from the safe source mouth."
    best = max(shallow, key=lambda p: (carry.x16(p[2]), -p[0], p[1]))
    point = lambda row: carry.pose(row[0], row[2]) | {"trial": row[1]}
    best_pace = max(carry.x16(samples[PACE]) for samples in data.values() if carry.live(samples[PACE]))
    return dict(first_stops=dict(sorted(Counter(f for f, _, _ in stops).items())),
                earliest_foot=point(min(shallow)), best_safe=point(best),
                max_7146_x16=best_pace, gain_over_prior_best_x16=best_pace-old_pace)


def down_replay(best, data):
    name, date = best["trial"], best["frame"]
    assert date == 7157 and best["x"] == 1347.9375 and best["camera"] == 1216
    original = OUT / "carry/candidates" / f"{name}.fm2"
    run = carry.load(OUT / "carry/run.json")
    assert carry.digest(original) == run["candidate_sha256"][original.name]
    _, lines, indexes, _ = carry.fm2.read_movie(original)
    trial = {"edits": [{"frame": date+1, "length": 1, "buttons": carry.DOWN}]}
    assert WITNESS.read_bytes() == carry.fm2.edited_movie(lines, indexes, trial)
    frames, sha = carry.pin_samples(WITNESS, OUT / "fceux-late-plant-down")
    assert all(frames[f] == data[name][f] for f in range(FIRST, date+1))
    down, next_update = frames[date+1], frames[date+2]
    assert (down[0x0E], down[0x6FF], carry.camera(down), down[0x750:0x752]) == (3, 3, 1219, b"\x2f\x00")
    assert (carry.camera(next_update), next_update[0x750:0x752]) == (1222, b"\x42\x08")
    assert frames[7208][0x751] == 8 and frames[7239][0x751] == 8
    return dict(movie_sha256=carry.digest(WITNESS), trace_sha256=sha, matching_native_samples=date-FIRST+1,
                destination_rewrite=date+2, loaded_entrance=frames[7208][0x751],
                points=[carry.pose(f, frames[f]) for f in (7146, 7157, 7158, 7159, 7160, 7206, 7208, 7239)])


def main():
    control, before, after, old_pace, proof = controls()
    validation = compare_prior(before, after, control)
    ranks = {f: frame_paths(f, control) for f in (7114, 7115)}
    assert sum(r[1]["checks"] for r in ranks.values()) <= 500_000
    cases, lookups = recipes({f: p for f, (p, _) in ranks.items()})
    data, receipt = carry_native(cases, control, lookups)
    native = inspect(data, old_pace)
    print(json.dumps(dict(control=proof, validation=validation,
                          exact={f: stats | {"leading": tops} for f, (tops, stats) in ranks.items()},
                          native=native | {"receipt": receipt}, pinned=down_replay(native["best_safe"], data)), indent=2))


if __name__ == "__main__":
    main()
