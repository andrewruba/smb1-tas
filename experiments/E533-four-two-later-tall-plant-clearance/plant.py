#!/usr/bin/env python3
"""Prepare a later stock NES jump from 4-2's tall pipe."""

from collections import Counter
from importlib.util import module_from_spec, spec_from_file_location
from itertools import product
import json
from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
LOCAL = ROOT / "local/experiments"
OUT = LOCAL / "E533"
E485 = HERE.parent / "E485-four-two-near-pipe-direct-rehop"
MOVIE = E485 / "candidates/direct-near-to-tall.fm2"
WITNESS = HERE / "candidates/late-tall-plant-clearance.fm2"
FIRST, SCOUT, ORIGIN, LAST = 7110, 7122, 7146, 7160
PIXEL = 16

spec = spec_from_file_location("e533_contact", HERE.parent / "E450-four-two-plant-free-source-camera-hold/contact.py")
contact = module_from_spec(spec)
spec.loader.exec_module(contact)
recovery, carry = contact.recovery, contact.carry
audit = recovery.audit
carry.OUT = OUT
GROUND_PADS = {"r": carry.RIGHT, "l": carry.BRAKE, "x": carry.BOTH, "n": carry.NEUTRAL}


def slots(ram, x):
    return [i for i in range(5) if ram[0x0F+i] and ram[0x16+i] == 13
            and 256*ram[0x6E+i] + ram[0x87+i] == x]


def controls():
    proof = carry.load(E485 / "evidence.json")
    main = proof["witness"]
    rows, sha = carry.pin_samples(MOVIE, LOCAL / "E485/fceux-direct-minimal")
    assert (carry.digest(MOVIE), sha) == (main["movie_sha256"], main["trace_sha256"])
    assert all(carry.digest(audit.GAME_DIR / file) == sha256 for file, sha256 in audit.GAME_SOURCE.items())
    first = rows[FIRST]
    assert (carry.x16(first), first[0xCE], first[0x1D], first[0x57]) == (19801, 64, 0, 40)
    assert slots(first, 1256) == [1] and first[0xCF+1] == 72
    assert all(gap(rows[f]) == 131 and rows[f][0x57] == 40 and not slots(rows[f], 1352) for f in range(FIRST, LAST+1))
    prior = LOCAL / "E485/rehop"
    trace_key = proof["rehop"]["receipt"]["trace_sha256"]
    assert carry.digest(prior / "trace.csv") == trace_key
    old = {f: ram for label, f, ram in carry.observed(prior) if label == main["label"] and f >= FIRST}
    assert old == {f: rows[f] for f in old}
    return rows, dict(movie_sha256=main["movie_sha256"], trace_sha256=sha, previous_rehop_trace_sha256=trace_key,
                      start=carry.pose(FIRST, first), plant_x=1256, plant_y=first[0xCF+1])


def gap(ram):
    return carry.x16(ram)//PIXEL - carry.camera(ram)


def pad_sequence(start, hold, end, preparation):
    return tuple(GROUND_PADS[p] for p in preparation) + carry.route(start-1, end, ((start, min(hold, end-start+1)),))


def scout_cases():
    for first in (7114, 7115):
        for pads in product(GROUND_PADS, repeat=first-FIRST-1):
            preparation = "".join(pads)
            yield f"jump-{first}-{preparation}", pad_sequence(first, 12, SCOUT, preparation)


def native(name, end, cases, rows, limit):
    job = carry.job_for(MOVIE, FIRST, end, cases, ((FIRST, end),))
    assert len(job["trials"]) <= limit
    variants, receipt = carry.batch(name, MOVIE, job, True)
    assert variants.pop("baseline") == {f: rows[f] for f in range(FIRST, end+1)}
    receipt.pop("candidates")
    return variants, receipt


def launch_phase(trial, data):
    f = int(trial.split("-")[1])
    first, after = data[f-1], data[f]
    grounded = carry.live(first) and (first[0x1D], first[0xCE]) == (0, 64) and not first[0x6FC] & 128
    rising = carry.live(after) and after[0x1D] == 1 and carry.signed(after[0x9F]) < 0
    return f, grounded and rising, first[0x700]


def scout(data):
    counts, leaders = Counter(), []
    for name, rows in data.items():
        f, actual, cache = launch_phase(name, rows)
        if not actual:
            counts[f"not_grounded_or_no_launch_{f}"] += 1
            continue
        counts[f"actual_launch_{f}"] += 1
        if cache < 25:
            counts[f"walking_class_{f}"] += 1
        if carry.live(rows[SCOUT]):
            counts[f"survives_{f}"] += 1
            if cache >= 25:
                counts[f"surviving_running_class_{f}"] += 1
                leaders.append((name, f, cache, rows))
    ranked = sorted(leaders, key=lambda p: (-carry.x16(p[3][SCOUT]), p[1], p[0]))
    states, keep = set(), []
    for f in (7114, 7115):
        for candidate in ranked:
            name, first, cache, rows = candidate
            if first != f:
                continue
            key = (first, carry.x16(rows[SCOUT]), rows[SCOUT][0xCE], rows[SCOUT][0x57], rows[SCOUT][0x705], rows[SCOUT][0x33])
            if key not in states:
                keep.append(candidate)
                states.add(key)
            if sum(p[1] == f for p in keep) >= 3:
                break
    return keep, dict(counts=dict(counts), choices=[dict(trial=name, cache=cache, launch=carry.pose(f, data[f]),
                                                       clearance=carry.pose(SCOUT, data[SCOUT]))
                                                  for name, f, cache, data in keep])


def follow_cases(roots):
    for name, first, _, _ in roots:
        prep = name.split("-")[2]
        for hold in (1, 2, 3, 4, 6, 8, 10, 12, 16, 24):
            yield f"{name}-a{hold}", pad_sequence(first, hold, LAST, prep)


def near_source(ram):
    return carry.live(ram) and carry.camera(ram) <= 1216 and ram[0x750:0x752] == b"\x2f\x00"


def follow(data, reference):
    support, safe, ceiling, starts = [], [], [], {}
    source_resets = []
    for name, rows in data.items():
        for f, ram in rows.items():
            if carry.live(ram) and f > FIRST:
                if safe_ceiling_hit(rows[f-1], ram):
                    ceiling.append((f, name, ram))
                if near_source(ram):
                    x = carry.x16(ram)
                    safe.append((x, f, name, ram))
                    if x >= 1325*16 and ram[0x57] == 0 and ram[0x785] == 16 and not rows[f-1][0x785]:
                        source_resets.append((f, name, ram))
                    if ram[0xCE] == 128 and ram[0x1D] == 0 and x >= 1332*16:
                        support.append((x, f, name, ram))
                        assert x < 1348*16, "Check actual effective Down from the safe mouth."
        root = rows[ORIGIN]
        if near_source(root) and not root[0x785] and carry.signed(root[0x9F]) >= 0 and gap(root) == 131:
            if carry.x16(root) >= carry.x16(reference[ORIGIN])-2*PIXEL:
                starts.setdefault(recovery.state(root), name)
    best = max(support or safe, key=lambda p: (p[0], -p[1], p[2]))
    rec = lambda row: carry.pose(row[1], row[3]) | {"trial": row[2]}
    return best[2], starts, dict(best_safe=rec(best), live_ceiling_contacts=len(ceiling),
                                  first_ceiling=rec((0, *min(ceiling))) if ceiling else None,
                                  first_source_resets=dict(sorted(Counter(f for f, _, _ in source_resets).items())),
                                  latest_reset=rec((0, *max(source_resets))) if source_resets else None,
                                  within_two_pixels_on_7146=len(starts), shallow_samples=len(support))


def safe_ceiling_hit(previous, ram):
    return carry.signed(previous[0x9F]) <= -2 and carry.signed(ram[0x9F]) >= 0 and ram[0xCE] < 48


def ordered(data, starts, control):
    if not starts:
        return None
    roots = dict(sorted(starts.items(), key=lambda p: (-p[0][0], p[1]))[:3])
    terrain = recovery.terrain(control[ORIGIN])
    resolve = recovery.collision_model(terrain)
    for name in roots.values():
        samples = data[name]
        assert all(recovery.terrain(samples[f]) == terrain and not slots(samples[f], 1352)
                   for f in range(ORIGIN, LAST+1))
        for f in range(ORIGIN+1, LAST+1):
            recovery.check_pair(samples[f-1], samples[f], resolve)
    recovery.future_reach = contact.foot_reach
    recovery.FIRST, recovery.LAST, recovery.MAX_ADVANCES = ORIGIN, LAST, 9_000_000
    return recovery.screen(roots, resolve)


def pin(name, native):
    path = OUT / "fceux-late-tall"
    frames, trace = carry.pin_samples(WITNESS, path)
    digest = carry.digest(WITNESS)
    assert digest == carry.load(OUT / "carry/run.json")["candidate_sha256"][name + ".fm2"]
    assert frames == native
    assert all(not slots(ram, 1352) for ram in frames.values())
    assert (frames[7114][0x1D], frames[7114][0x700], frames[7115][0x1D], carry.signed(frames[7115][0x9F])) == (0, 25, 1, -5)
    assert slots(frames[7115], 1256) == [1] and slots(frames[7117], 1256) == [1]
    boxes = {f: dict(player=list(frames[f][0x4AC:0x4B0]), plant=list(frames[f][0x4B4:0x4B8])) for f in (7115, 7117)}
    assert boxes[7115]["player"][2] < boxes[7115]["plant"][0]
    assert boxes[7117]["player"][3] < boxes[7117]["plant"][1]
    return dict(movie_sha256=digest, trace_sha256=trace, matching_native_samples=len(frames), plant_boxes=boxes,
                points=[carry.pose(f, frames[f]) for f in (7114, 7115, 7117, 7122, 7123, 7146, 7151, 7157, 7160)])


def main():
    rows, root = controls()
    variants, scout_proof = native("prepare", SCOUT, scout_cases(), rows, 320)
    assert scout_proof["advances"] <= 12000
    picks, scouting = scout(variants)
    data, close_proof = native("carry", LAST, follow_cases(picks), rows, 60)
    assert close_proof["advances"] <= 11000
    selected, roots, report = follow(data, rows)
    result = dict(control=root, preparation=scouting | {"receipt": scout_proof},
                  carry=report | {"receipt": close_proof}, selected=selected, ordered=ordered(data, roots, rows),
                  pinned=pin(selected, data[selected]))
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
