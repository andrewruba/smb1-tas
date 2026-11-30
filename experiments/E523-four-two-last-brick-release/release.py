#!/usr/bin/env python3
"""Replay actual last-brick launch and release changes in NES 4-2."""

from collections import Counter
import csv
from importlib.util import module_from_spec, spec_from_file_location
from itertools import product
import json
from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
LOCAL = ROOT / "local/experiments"
OUT = LOCAL / "E523"
FIRST, SUPPORT, ORIGIN, LAST, END = 7055, 7138, 7146, 7160, 7163
PIXEL = 16
ANCHOR = "near-7056-a17-direct-7087-a30"
LOCK = "r7087-a30-run"
E481 = HERE.parent / "E481-four-two-early-stack-source"
E485 = HERE.parent / "E485-four-two-near-pipe-direct-rehop"
SELECTED = HERE / "candidates/braked-last-brick.fm2"

spec = spec_from_file_location("e523_contact", HERE.parent / "E450-four-two-plant-free-source-camera-hold/contact.py")
contact = module_from_spec(spec)
spec.loader.exec_module(contact)
recovery = contact.recovery
carry, audit = recovery.carry, recovery.audit
carry.OUT = OUT


def controls():
    proof = carry.load(E481 / "evidence.json")["pin"]
    movie = E481 / "candidates/stacked-shore-cap.fm2"
    rows, trace = carry.pin_samples(movie, LOCAL / "E481" / ("pin-" + proof["label"]))
    assert (carry.digest(movie), trace) == (proof["movie_sha256"], proof["trace_sha256"])
    assert all(gap(rows[f]) == 131 and rows[f][0x57] == 40 for f in range(FIRST, END+1))
    assert all(carry.digest(audit.GAME_DIR / file) == sha for file, sha in audit.GAME_SOURCE.items())
    archive = LOCAL / "E485/direct"
    prior = carry.load(E485 / "evidence.json")["direct"]["receipt"]
    assert carry.digest(archive / "trace.csv") == prior["trace_sha256"]
    old = {f: ram for name, f, ram in carry.observed(archive) if name == ANCHOR}
    assert (carry.x16(old[SUPPORT]), old[SUPPORT][0xCE], old[SUPPORT][0x1D], old[SUPPORT][0x57]) == (20921, 112, 0, 40)
    assert carry.camera(old[SUPPORT]) == 1176
    return movie, rows, old, dict(movie_sha256=proof["movie_sha256"], trace_sha256=trace,
                                   direct_trace_sha256=prior["trace_sha256"])


def long_jumps():
    for f, hold, (label, prep) in product((7087, 7088), range(29, 41), (("run", carry.RIGHT), ("left", carry.BRAKE))):
        yield f"r{f}-a{hold}-{label}", carry.route(FIRST, END, ((7056, 17), (f, hold)), ((f-1, f-1, prep),))


def edge_late():
    for back, (label, mask) in product(range(4), (("run", carry.RIGHT), ("left", carry.BRAKE), ("both", carry.BOTH),
                                                 ("coast", carry.NEUTRAL))):
        changes = [(SUPPORT+1, SUPPORT+1, mask)]
        if back:
            changes.append((SUPPORT+1-back, SUPPORT, carry.BRAKE))
        yield f"b{back}-{label}", carry.route(FIRST, END, ((7056, 17), (7087, 30)), changes)


def native(name, movie, rows, cases, limit):
    clips = ((7055, 7055), (7086, 7090), (7134, END))
    job = carry.job_for(movie, FIRST, END, cases, clips)
    assert len(job["trials"]) <= limit
    data, receipt = carry.batch(name, movie, job, True)
    assert data.pop("baseline") == {f: rows[f] for begin, end in clips for f in range(begin, end+1)}
    receipt.pop("candidates")
    return data, receipt


def gap(ram):
    return carry.x16(ram)//PIXEL - carry.camera(ram)


def safe(ram):
    return carry.live(ram) and carry.camera(ram) <= 1216 and ram[0x750:0x752] == b"\x2f\x00"


def ground_on_brick(ram):
    return carry.live(ram) and (ram[0x1D], ram[0xCE]) == (0, 112) and 1280*16 <= carry.x16(ram) < 1312*16


def score(data):
    first, brick, safe_rows = [], [], []
    counts = Counter()
    for label, samples in data.items():
        prev = None
        for f, ram in samples.items():
            if ground_on_brick(ram) and f >= 7134:
                brick.append((f, label, ram))
            if 7140 <= f <= LAST and safe(ram):
                x = carry.x16(ram)
                safe_rows.append((x, f, label, ram))
                if prev and ram[0x785] == 16 and not prev[0x785] and ram[0x57] == 0:
                    first.append((f, label, ram))
                if (ram[0x1D], ram[0xCE]) == (0, 128) and x >= 1348*16:
                    counts["qualifying_mouths"] += 1
            prev = ram
    assert not counts["qualifying_mouths"], "Replay actual Down from the observed mouth."
    x, date, name, sample = max(safe_rows, key=lambda row: (row[0], -row[1], row[2]))
    expr = lambda pt: carry.pose(pt[0], pt[2]) | {"trial": pt[1]}
    return brick, dict(grounded_brick_rows=len(brick), distinct_brick_dates=sorted({f for f, _, _ in brick}),
                       first_safe_stops=dict(sorted(Counter(f for f, _, _ in first).items())),
                       best_safe=carry.pose(date, sample) | {"trial": name},
                       first_brick=expr(min(brick)) if brick else None,
                       last_brick=expr(max(brick)) if brick else None)


def extra_prefixes(data, brick):
    roots = {}
    for f, name, ram in sorted(brick, key=lambda p: (-p[0], -carry.x16(p[2]), p[1])):
        if f <= SUPPORT or carry.x16(ram) >= 1309*PIXEL or ram[0x6FC] & 0x80:
            continue
        roots.setdefault((f, ram), (f, name))
    plans = []
    past = dict(edge_late())
    for f, name in list(roots.values())[:2]:
        for hold, (label, pad) in product((1, 2, 3, 6), (("run", carry.RIGHT), ("coast", carry.NEUTRAL))):
            prefix = past[name][:f-FIRST]
            tail = carry.route(f, END, ((f+1, hold),), ((f+1, f+1, pad),))
            plans.append((f"{name}-a{f+1}n{hold}-{label}", prefix + tail))
    return plans, list(roots.values())[:2]


def ordered(long, late, control):
    samples = {"edge-b3-left": late["b3-left"], "long-r7087-a31-run": long["r7087-a31-run"],
               "long-r7088-a31-run": long["r7088-a31-run"]}
    tiles = recovery.terrain(control[ORIGIN])
    resolve = recovery.collision_model(tiles)
    roots = {}
    for name, trace in samples.items():
        first = trace[ORIGIN]
        assert safe(first) and gap(first) == 131 and first[0x57] == 40 and not first[0x785]
        assert carry.signed(first[0x9F]) >= 0 and carry.x16(first) >= carry.x16(control[ORIGIN])-16
        for f in range(ORIGIN, LAST+1):
            ram = trace[f]
            assert recovery.terrain(ram) == tiles and not ram[0x3A1] and not ram[0x723]
            assert all(not ram[0x0F+i] or not 1300 <= 256*ram[0x6E+i]+ram[0x87+i] <= 1400 for i in range(5))
            if f > ORIGIN:
                recovery.check_pair(trace[f-1], ram, resolve)
        roots[recovery.state(first)] = name
    assert len(roots) == len(samples)
    recovery.FIRST, recovery.LAST, recovery.MAX_ADVANCES = ORIGIN, LAST, 9_000_000
    recovery.future_reach = contact.foot_reach
    return dict(expected_native_pairs=len(roots)*(LAST-ORIGIN),
                roots=[dict(name=name, state=state) for state, name in roots.items()],
                result=recovery.screen(roots, resolve))


def pin(native):
    folder = OUT / "fceux-braked-last-brick"
    frames, trace = carry.pin_samples(SELECTED, folder)
    digest = carry.digest(SELECTED)
    proof = carry.load(OUT / "edge/run.json")
    assert digest == proof["candidate_sha256"]["b3-left.fm2"]
    assert all(frames[f] == ram for f, ram in native.items())
    with (folder / "hooks.csv").open(newline="") as stream:
        contact_rows = [row for row in csv.DictReader(stream) if row["frame"] == "7149"
                        and row["site"] in ("foot_check", "ground_land", "impede")]
    assert [row["site"] for row in contact_rows] == ["foot_check", "impede"]
    assert (contact_rows[-1]["s4"], contact_rows[-1]["s0"], contact_rows[-1]["speed"]) == ("8", "1", "40")
    return dict(movie_sha256=digest, trace_sha256=trace, matching_native_samples=len(native), foot_depth=8,
                points=[carry.pose(f, frames[f]) for f in (7138, 7139, 7146, 7148, 7149, 7150, 7151, 7160)])


def main():
    movie, rows, archive, proof = controls()
    long, first = native("long", movie, rows, long_jumps(), 48)
    assert all(long[LOCK][f] == archive[f] for f in long[LOCK] if f in archive)
    _, long_score = score(long)
    late, second = native("edge", movie, rows, edge_late(), 16)
    brick, late_score = score(late)
    plans, roots = extra_prefixes(late, brick)
    extra = None
    if plans:
        jump, third = native("extra", movie, rows, plans, 16)
        _, more = score(jump)
        extra = more | {"receipt": third, "roots": roots}
    assert first["advances"] + second["advances"] + (extra["receipt"]["advances"] if extra else 0) <= 32_000
    result = dict(control=proof, long=long_score | {"receipt": first}, edge=late_score | {"receipt": second},
                  extra=extra, ordered=ordered(long, late, rows), pinned=pin(late["b3-left"]))
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
