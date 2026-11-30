#!/usr/bin/env python3
"""Compare stock running jumps from the early NES 4-2 tall-pipe top."""

from importlib.util import module_from_spec, spec_from_file_location
from itertools import product
import json
from pathlib import Path
import shutil


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = ROOT / "local/experiments/E514"
E510 = HERE.parent / "E510-four-two-fast-near-pipe-shallows"
spec = spec_from_file_location("e514_near_shallows", E510 / "shallows.py")
near = module_from_spec(spec)
spec.loader.exec_module(near)
carry, source = near.carry, near.source
FIRST, END, SOURCE = near.FIRST, 7138, 7160


def original_supports():
    control, fast, _, _, pins = near.verified()
    expected = carry.load(E510 / "evidence.json")["follow"]["receipt"]
    archive = near.OUT / expected["batch"]
    receipt = carry.load(archive / "run.json")
    assert receipt["status"] == "complete" and receipt["counters"]["control_replays"] == 1
    tools = carry.load(ROOT / "toolchain.json")
    assert receipt["hashes_sha256"]["movie"] == carry.digest(near.MOVIE)
    assert receipt["hashes_sha256"]["rom"] == tools["baseline"]["rom_file_sha256"]
    assert receipt["hashes_sha256"]["runner"] == carry.digest(ROOT / tools["nesl"]["executable_path"])
    sha = carry.digest(archive / "trace.csv")
    assert sha == receipt["outputs_sha256"]["trace.csv"] == expected["trace_sha256"]
    starts = {}
    for label, frame, ram in carry.observed(archive):
        if not label.startswith("near-") or not 7090 <= frame <= 7096:
            continue
        if carry.live(ram) and (ram[0xCE], ram[0x1D], ram[0x57]) == (64, 0, 40) and not ram[0x6FC] & 128:
            assert near.gap(ram) == 112 and ram[0x785] == 0
            starts.setdefault(label, (frame, ram))
    roots = {}
    for label, (f, ram) in sorted(starts.items(), key=lambda item: (item[1][0], -carry.x16(item[1][1]), item[0])):
        motion = (f, carry.x16(ram), ram[0x705], ram[0x33], ram[0x416])
        roots.setdefault(motion, (label, f, ram))
    selected = list(roots.values())[:3]
    tapes = {}
    for label, _, _ in selected:
        movie = archive / "candidates" / f"{label}.fm2"
        assert carry.digest(movie) == receipt["candidate_sha256"][movie.name]
        tapes[label] = near.composition.vine.controller(movie)
    return control, fast, selected, tapes, dict(archive_trace_sha256=sha, source_pins=pins["pins"],
        with_running_tall_support=len(starts), distinct_supports=len(roots), selected=[near.pose(row) for row in selected])


def planned(supports, tapes):
    masks, confirm = {}, {}
    for label, f, ram in supports:
        for delay, length in product(range(3), (1, 2, 4, 6, 8, 12, 18)):
            jump = f+1+delay
            head = tapes[label][FIRST:f]
            body = carry.route(f, END, [(jump, length)])
            case = f"{label}-jump{jump}-a{length}"
            masks[case], confirm[case] = head+body, (f, ram)
    assert len(masks) <= 63
    return masks, confirm


def native(masks, controls, checks):
    job = carry.job_for(near.MOVIE, FIRST, END, masks.items(), ((FIRST, END),))
    assert job["limits"]["max_emulated_frames"] <= 15_500
    data, receipt = carry.batch("tall-rehop", near.MOVIE, job, True)
    restored = data.pop("baseline")
    assert all(restored[f] == controls[f] for f in range(FIRST, max(controls)+1))
    for name, samples in data.items():
        f, ram = checks[name]
        assert samples[f] == ram
    return data, receipt


def select(data, receipt, old):
    live_end, cleared, cap, gap_leads, ordinary_mouth, brick = [], [], [], [], [], []
    for name, rows in data.items():
        seen_clear = False
        for f in range(7093, END+1):
            r = rows[f]
            if not carry.live(r):
                continue
            x = carry.x16(r)
            if not seen_clear and x >= 1267*16:
                cleared.append((name, f, r))
                seen_clear = True
            if 1280*16 <= x < 1312*16 and r[0x1D] == 0 and r[0xCE] == 112:
                brick.append((name, f, r))
            if f == END:
                live_end.append((name, f, r))
                if r[0x57] == 40:
                    cap.append((name, f, r))
                    if near.gap(r) > 112:
                        gap_leads.append((name, f, r))
                if near.gap(r) >= 132 and x+40*(SOURCE-f) >= 1348*16 and r[0x750:0x752] == bytes((47, 0)):
                    ordinary_mouth.append((name, f, r))
    def rank(item):
        _, f, r = item
        return carry.x16(r), r[0x57], near.gap(r), -f, item[0]
    best = max(ordinary_mouth or gap_leads or cap or live_end, key=rank, default=None)
    lead_x16 = carry.x16(data[best[0]][7132])-carry.x16(old[7132]) if best else None
    return best, dict(receipt={k: v for k, v in receipt.items() if k != "candidates"},
        clears_tall_plant=len(cleared), first_clearance=near.pose(min(cleared, key=lambda r: r[1], default=None)),
        brick_supports=len({r[0] for r in brick}), first_brick=near.pose(min(brick, key=lambda r: r[1], default=None)),
        live_at_7138=len(live_end), cap_at_7138=len(cap), cap_and_gap_gain=len(gap_leads), potential_source=len(ordinary_mouth),
        leading=near.pose(best), lead_at_7132_x16=lead_x16)


def confirm(best, data, receipt):
    if best is None:
        return None
    name, _, _ = best
    tape = OUT / receipt["batch"] / "candidates" / f"{name}.fm2"
    assert carry.digest(tape) == receipt["candidates"][tape.name]
    source.window.OUT, source.window.FIRST, source.window.LAST = OUT, FIRST, END
    pinned, sha = source.window.pin(tape, "early-tall")
    assert pinned == data[name]
    saved = HERE / "candidates/early-tall-from-shallow.fm2"
    saved.parent.mkdir(exist_ok=True)
    shutil.copyfile(tape, saved)
    return dict(tape=saved.relative_to(HERE).as_posix(), trace_sha256=sha, movie_sha256=carry.digest(tape),
                matched=len(pinned), points=[carry.pose(f, pinned[f]) for f in (7053, 7092, 7093, 7102, 7110, 7121, 7132, END)])


def run():
    carry.OUT = OUT
    control, old, supports, tapes, inherited = original_supports()
    masks, checks = planned(supports, tapes)
    data, receipt = native(masks, control, checks)
    best, observed = select(data, receipt, old)
    return dict(inherited=inherited, observed=observed, pinned=confirm(best, data, receipt))


if __name__ == "__main__":
    print(json.dumps(run(), indent=2))
