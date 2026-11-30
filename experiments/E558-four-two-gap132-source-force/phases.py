#!/usr/bin/env python3
"""Change capped airborne force on an observed NES 4-2 route."""

import json
from pathlib import Path
import shutil
import sys


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = ROOT / "local/experiments/E558"
E551 = HERE.parent / "E551-four-two-gap132-precrest-force"
PARENT = E551 / "candidates/precrest-vine.fm2"
ENTRY = E551 / "candidates/precrest-intended-source.fm2"
SUPPORT, EARLY, LATCH = 7157, 7167, 7168
MAX_CHECKS = 8_000_000
E550 = HERE.parent / "E550-four-two-gap132-vine-composition"

sys.path.insert(0, str(E550))
import latch
from latch import brake, carry


def raw(pad):
    return sum(1 << bit for bit, button in enumerate(pad) if button != ".")


def position_signature(row):
    addresses = (0x0e, 0x1d, 0x57, 0x9f, 0xb5, 0xce, 0x416, 0x433, 0x490,
                 0x6ff, 0x700, 0x750, 0x751, 0x785)
    return carry.x16(row), carry.camera(row), tuple(row[address] for address in addresses)


def input_rows(movie):
    _, lines, indices, _ = carry.fm2.read_movie(movie)
    return [lines[index].split(b"|")[2].decode("ascii") for index in indices]


def control():
    local = OUT.parent / "E551"
    evidence = carry.load(E551 / "evidence.json")["vine"]
    rows, trace = carry.pin_samples(PARENT, local / "fceux-precrest-vine-offscreen")
    assert (trace, carry.digest(PARENT)) == (evidence["trace_sha256"], evidence["movie_sha256"])
    retained = evidence["entry"]["retained"]
    pinned, checked_trace = carry.pin_samples(ENTRY, local / "fceux-precrest-one-row-entry-offscreen")
    assert (checked_trace, carry.digest(ENTRY)) == (retained["trace_sha256"], retained["movie_sha256"])
    assert rows[SUPPORT] == pinned[SUPPORT] and latch.floor(pinned[SUPPORT])
    assert all(latch.floor(rows[f]) for f in range(SUPPORT, SUPPORT + 4))
    assert not any(latch.source_plant(row) for row in rows.values())
    start = brake.movement(pinned[SUPPORT])
    before_latch = None
    for f in range(SUPPORT + 1, LATCH + 1):
        old, new = pinned[f - 1], pinned[f]
        start = brake.step(start, *brake.input_class(new[0x6fc], True, True))
        assert start == brake.movement(new)
        assert carry.x16(new) - carry.x16(old) == start[0]
        if f == EARLY:
            before_latch = dict(x=carry.x16(new) / 16, raw=start[0], camera=carry.camera(new))
    assert pinned[LATCH][0x0e] == 3 and pinned[LATCH][0x6ff] == 0
    return rows, before_latch, dict(parent_trace_sha256=trace, parent_movie_sha256=carry.digest(PARENT),
                                    entry_trace_sha256=checked_trace, entry_movie_sha256=carry.digest(ENTRY),
                                    matched_ground_steps=LATCH-SUPPORT, before_latch=before_latch,
                                    support=carry.pose(SUPPORT, rows[SUPPORT]))


def coast_dates(rows):
    eligible = []
    for f in range(7032, SUPPORT + 1):
        old, new = rows[f - 1], rows[f]
        pad = new[0x6fc]
        if old[0x1d] not in (1, 2) or pad & 3 != 1:
            continue
        if not all(row[0x490] == 255 and row[0x33] == row[0x45] == 1
                   and row[0x57] == row[0x700] == 40 for row in (old, new)):
            continue
        before, after = brake.movement(old), brake.movement(new)
        coast = brake.step(before, *brake.input_class(pad & ~1, False, False))
        if (after[1] - before[1]) % 256 != 228 or after[:1] + after[2:] != coast[:1] + coast[2:]:
            continue
        assert coast[1] == before[1]
        assert carry.x16(new) - carry.x16(old) == 40
        eligible.append(f)
    assert len(eligible) >= 63
    return eligible[-63:]


def realize(rows):
    dates = coast_dates(rows)
    first = dates[0] - 1
    stock = input_rows(PARENT)
    named = {}
    for total in range(1, 64):
        coast = set(dates[-total:])
        named[f"coast-{total:02d}"] = tuple(
            "." + stock[f - 1][1:] if f in coast else stock[f - 1]
            for f in range(first + 1, SUPPORT + 1))
    carry.OUT = OUT
    job = carry.job_for(PARENT, first, SUPPORT, named.items(), ((first, SUPPORT),))
    assert job["limits"]["max_emulated_frames"] <= 17_000
    native, receipt = carry.batch("cap-coasts", PARENT, job, True)
    assert all(row == rows[f] for f, row in native.pop("baseline").items())
    good = {brake.movement(rows[SUPPORT])[1]: (PARENT, rows[SUPPORT], 0)}
    missed = {}
    original = carry.fm2.read_movie(PARENT)[3]
    expected = {f: position_signature(rows[f]) for f in range(first, SUPPORT + 1)}
    for total, (name, samples) in enumerate(native.items(), 1):
        differed = next((f for f, row in samples.items()
                         if position_signature(row) != expected[f] or latch.source_plant(row)), None)
        if differed is not None:
            missed[name] = differed
            continue
        parent = OUT / receipt["batch"] / "candidates" / f"{name}.fm2"
        assert carry.digest(parent) == receipt["candidates"][parent.name]
        edited = carry.fm2.read_movie(parent)[3]
        assert edited[:first] == original[:first] and edited[SUPPORT:] == original[SUPPORT:]
        assert all(a[0] == b[0] and a[2] == b[2] for a, b in zip(edited, original, strict=True))
        state = brake.movement(samples[SUPPORT])
        assert state[1] == (brake.movement(rows[SUPPORT])[1] - 228 * total) % 256
        assert state[1] not in good
        good[state[1]] = parent, samples[SUPPORT], total
    proof = dict(dates=dates, first=first, trials=receipt["trials"], advances=receipt["advances"],
                 matched_position_samples=len(expected),
                 trace_sha256=receipt["trace_sha256"], excluded=missed,
                 phases={f: n for f, (_, _, n) in sorted(good.items())})
    return good, proof


def scan(phases, deadline, extra):
    brake.BRANCH, brake.DEADLINE, brake.MAX_EXTRA = SUPPORT, deadline, extra
    brake.pace_possible.cache_clear()
    reports, best, moves = [], [], 0
    for force, (_, start, removed) in sorted(phases.items()):
        result = brake.scan({SUPPORT: start})
        assert result["evaluations"] + moves <= MAX_CHECKS
        moves += result["evaluations"]
        last = result["deadlines"][-1]
        reports.append(dict(force=force, coasts=removed, evaluations=result["evaluations"],
                            frontier=last["states"], entries=last["entries"], extra=last["extra_pixels"]))
        for leader in result["leaders"]:
            x, movement = carry.x16(start), brake.movement(start)
            before = {}
            for date, pad in enumerate(leader["pads"], SUPPORT + 1):
                movement = brake.step(movement, *brake.input_class(raw(pad), True, True))
                x += movement[0]
                if date == EARLY and date < leader["frame"]:
                    before = dict(x=x/16, raw=movement[0], camera=x//16-132)
            best.append(dict(force=force, coasts=removed, earliest_probe=before, leader=leader))
    best.sort(key=lambda e: (e["leader"]["frame"], e["earliest_probe"].get("raw", 0),
                             -e["earliest_probe"].get("x", 0), -e["leader"]["x"], e["coasts"]))
    closest = min((p["extra"] for p in reports if p["extra"] is not None), default=None)
    return best, dict(deadline=deadline, evaluations=moves, qualifying_phases=sum(row["entries"] > 0 for row in reports),
                      closest_extra=closest, phases=reports, best=best[:1])


def verify(choice, phases):
    latch.OUT = OUT
    force = choice["force"]
    parent, start, _ = phases[force]
    report = dict(start=carry.pose(SUPPORT, start), leaders=[choice["leader"]])
    name = "capped-force"
    movie, proof = latch.replay(name, parent, {SUPPORT: start}, report)
    output = HERE / "candidates" / f"capped-force-{proof['latch']}.fm2"
    output.parent.mkdir(exist_ok=True)
    shutil.copyfile(movie, output)
    return dict(path=output.relative_to(HERE).as_posix(), **proof)


def matched_brake(choice, original, winning):
    """Replay the same motion from the verified earlier position and matched force."""
    assert choice["force"] == brake.movement(original[SUPPORT])[1] == 80
    assert choice["leader"]["frame"] == EARLY
    older_movie = OUT.parent / "E550/gap132-combined-vine-source.fm2"
    older, older_trace = carry.pin_samples(older_movie, OUT.parent / "E550/fceux-combined-vine-source-offscreen")
    composition = carry.load(E550 / "entry-evidence.json")["composition"]
    assert (carry.digest(older_movie), older_trace) == (composition["movie_sha256"], composition["trace_sha256"])
    assert brake.movement(older[SUPPORT])[1] == 140
    dates = coast_dates(older)[-7:]
    moves = input_rows(older_movie)
    changes = {f: "." + moves[f - 1][1:] for f in dates}
    pads = choice["leader"]["pads"]
    changes.update(enumerate(pads, SUPPORT + 1))
    movie = latch.write(older_movie, changes, OUT / "matched-sixteenth-control.fm2")
    control_rows, trace = latch.original_start(movie, "matched-sixteenth-control", dates[0] - 1, 7248)
    assert control_rows[dates[0] - 1] == older[dates[0] - 1]
    assert all(position_signature(control_rows[f]) == position_signature(older[f])
               for f in range(dates[0] - 1, SUPPORT + 1))
    stock_start, lead_start = control_rows[SUPPORT], original[SUPPORT]
    assert brake.movement(stock_start) == brake.movement(lead_start)
    assert carry.x16(lead_start) - carry.x16(stock_start) == 1
    assert latch.floor(stock_start)

    lead_movie = HERE / winning["path"]
    lead_rows, lead_trace = latch.original_start(lead_movie, "capped-force-entry", SUPPORT, 7248)
    assert lead_trace == winning["trace_sha256"]
    for f, pad in enumerate(pads, SUPPORT + 1):
        base, lead = control_rows[f], lead_rows[f]
        assert raw(pad) == base[0x6fc] == lead[0x6fc]
        predicted = brake.step(brake.movement(control_rows[f-1]), *brake.input_class(raw(pad), True, True))
        assert predicted == brake.movement(base) == brake.movement(lead)
        assert carry.x16(lead) - carry.x16(base) == 1
    assert carry.x16(lead_rows[EARLY - 1]) == 1348 * 16
    assert control_rows[EARLY][0x0e] == lead_rows[EARLY][0x0e] == 3
    assert (control_rows[EARLY][0x6ff], lead_rows[EARLY][0x6ff]) == (1, 0)
    wrong = next(f for f in range(EARLY, EARLY + 49) if control_rows[f][0x750:0x752] == bytes((66, 8)))
    checkpoints = (SUPPORT, EARLY - 1, EARLY, wrong)
    return dict(older_movie_sha256=carry.digest(older_movie), older_trace_sha256=older_trace,
                control_movie_sha256=carry.digest(movie), control_trace_sha256=trace, extra_coasts=dates,
                first_wrong_destination=wrong,
                control=[carry.pose(f, control_rows[f]) for f in checkpoints],
                faster=[carry.pose(f, lead_rows[f]) for f in checkpoints])


def run():
    rows, control_ready, controls = control()
    phases, native = realize(rows)
    earlier, early_scan = scan(phases, EARLY, 16)
    result = dict(controls=controls, native=native, early_scan=early_scan)
    if earlier:
        result["pinned"] = verify(earlier[0], phases)
        result["matched_brake"] = matched_brake(earlier[0], rows, result["pinned"])
        return result

    tied, tie_scan = scan(phases, LATCH, 0)
    result["tie_scan"] = tie_scan
    if tied:
        best = tied[0]["earliest_probe"]
        if best["raw"] < control_ready["raw"] or (
                best["raw"] == control_ready["raw"] and best["x"] > control_ready["x"]):
            result["pinned"] = verify(tied[0], phases)
    return result


if __name__ == "__main__":
    print(json.dumps(run(), indent=2))
