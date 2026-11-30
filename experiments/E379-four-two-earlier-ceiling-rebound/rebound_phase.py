#!/usr/bin/env python3
"""Measure the first gap after an earlier ceiling bump and west-bank reland."""

import argparse
from collections import Counter
from itertools import product
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "experiments/E378-four-two-ceiling-rebound-gap"))
import rebound
import refine


carry, gap, model, shelf = rebound.carry, rebound.gap, rebound.model, rebound.shelf
MOVIE, ARCHIVE = rebound.MOVIE, rebound.ARCHIVE
OUT = ROOT / "local/experiments/E379"
DONOR = gap.PREVIOUS / "candidates/upper-gap-contact.fm2"
FIRST, END = 6758, 6794
PRIMARY = "j6761-a8-coast0-gap"
RIGHT, B = carry.RIGHT, carry.NEUTRAL
BATCH = "earlier-bump-001"


def pose(frame, ram):
    return carry.pose(frame, ram) | dict(cached=ram[0x700], y_force=ram[0x433],
                                        y_fraction=ram[0x416], run_timer=ram[0x783])


def controls():
    archive, trace = carry.pin_samples(MOVIE, ARCHIVE)
    donor, donor_trace = carry.pin_samples(DONOR, gap.ARCHIVE / "pinned-gap")
    assert carry.digest(MOVIE) == rebound.upper.MOVIE_SHA
    assert carry.x16(archive[FIRST]) == 6449 and carry.camera(archive[FIRST]) == 291
    assert [archive[FIRST][i] for i in (0xCE, 0x57, 0x700, 0x705, 0x6FC, 0x784)] == [112, 40, 40, 28, 65, 0]
    tiles = gap.terrain(archive[FIRST])
    assert [tiles[x, 80] for x in (416, 432)] == [0x52, 0x52]
    assert [tiles[x, 144] for x in (448, 464, 480)] == [0x5A, 0, 0x52]
    _, base_lines, base_indices, base_masks = carry.fm2.read_movie(MOVIE)
    _, donor_lines, donor_indices, donor_masks = carry.fm2.read_movie(DONOR)
    assert base_masks[:6781] == donor_masks[:6781]
    assert all(archive[frame] == donor[frame] for frame in range(6775, 6782))
    assert [carry.x16(archive[frame]) for frame in (6781, 6784)] == [7369, 7489]
    suffix = tuple(donor_lines[donor_indices[frame - 1]].split(b"|")[2].decode("ascii")
                   for frame in range(6782, 6789))
    expected_right = b"R.....B."
    assert all(base_lines[base_indices[frame - 1]].split(b"|")[2] == expected_right
               for frame in range(FIRST, END + 1))
    proof = dict(movie_sha256=carry.digest(MOVIE), trace_sha256=trace, donor_sha256=carry.digest(DONOR),
                 donor_trace_sha256=donor_trace, root=pose(FIRST, archive[FIRST]),
                 donor_control=[pose(frame, donor[frame]) for frame in range(6781, 6792)])
    return archive, suffix, proof


def schedules(suffix):
    for launch, hold, coast, paste in product(range(6759, 6763), (7, 8, 9), range(4), (False, True)):
        changes = [(launch + offset, launch + offset, B) for bit, offset in ((1, 7), (2, 8)) if coast & bit]
        if paste:
            changes.extend((frame, frame, mask) for frame, mask in enumerate(suffix, 6782))
            changes.append((6789, 6791, B))
        name = f"j{launch}-a{hold}-coast{coast}-{'gap' if paste else 'right'}"
        yield name, carry.route(FIRST, END, ((launch, hold),), changes)


def bump(samples, frame):
    before, now = samples[frame - 1], samples[frame]
    x, y = carry.x16(now) // 16, now[0xCE]
    cell = (x + 8) & ~15, (y + 18) & ~15
    slot = before[0x3EE] & 1
    values = tuple(now[addr + slot] for addr in (0x26, 0x3E4, 0x3E6, 0x3E8))
    low = 0xD0 + cell[0] // 16 % 16
    valid = (cell in ((416, 80), (432, 80)) and gap.terrain(before)[cell] == 0x52
             and gap.terrain(now)[cell] == 0x23 and now[0x9F] == 0
             and values == (1, 48, low, 0x52) and now[0x3EE] == slot ^ 1)
    return dict(tile=cell, slot=slot, values=values, valid=valid, pose=pose(frame, now))


def watch(samples):
    date = next((f for f in range(FIRST + 1, END + 1) if samples[f][0x784] == 16), None)
    if date is None:
        return dict(reason="no bump", contact=None)
    collision = bump(samples, date)
    if not collision["valid"]:
        return dict(reason="ceiling or slot mismatch", bump=collision, contact=None)
    reland, departed, shallow, floor, contacts = None, None, None, None, []
    fell = False
    for f in range(date + 1, END + 1):
        raw = samples[f]
        if not carry.live(raw) or raw[0x750:0x752] != bytes((47, 0)):
            return dict(reason="not live at intended destination", bump=collision, contact=None)
        state = shelf.observed(raw)
        y, x = state.y, state.x // 16
        if state.state == 0 and y == 112 and x <= 460 and departed is None:
            if not fell:
                reland = pose(f, raw)
                fell = True
        if fell and departed is None and state.state != 0 and x >= 461:
            departed = pose(f, raw)
        if shallow is None and state.state != 0 and 461 <= x < 468 and 112 <= y <= 116 and state.vy >= 0:
            shallow = pose(f, raw)
        kind = rebound.upper.classify(state, gap.terrain(raw))
        if shallow is not None and kind:
            contacts.append(pose(f, raw) | {"kind": kind})
        if shallow is not None and 468 <= x <= 488 and state.state == 0 and y == 128 and floor is None:
            floor = pose(f, raw)
    first = contacts[0] if contacts else None
    reason = None
    if shallow is None or first is None:
        reason = "no live shallow-to-X480 correction"
    elif reland is not None and (departed is None or departed["y_fraction"] >= 64):
        reason = "west-bank departure lacks lower phase"
    return dict(reason=reason, bump=collision, reland=reland, departed=departed, shallow=shallow,
                contact=first, contacts=contacts, floor=floor)


def scout(play):
    archive, suffix, proof = controls()
    carry.OUT = OUT
    job = carry.job_for(MOVIE, FIRST, END, list(schedules(suffix)), ((FIRST, END),))
    assert len(job["trials"]) == 96 and job["limits"]["max_emulated_frames"] <= 11000
    samples, receipt = carry.batch(BATCH, MOVIE, job, play)
    assert samples.pop("baseline") == {f: archive[f] for f in range(FIRST, END + 1)}
    observations = {name: watch(rows) for name, rows in samples.items()}
    reasons = Counter(row["reason"] or "eligible geometry" for row in observations.values())
    counts = Counter(str(row["bump"]["tile"]) for row in observations.values() if (row.get("bump") or {}).get("valid"))
    primary_rows = [pose(f, samples[PRIMARY][f]) for f in range(6780, 6793)]
    result = dict(controls=proof, receipt={k: v for k, v in receipt.items() if k != "candidates"},
                  reasons=dict(reasons), bump_tiles=dict(counts), primary=observations[PRIMARY],
                  primary_rows=primary_rows)
    return result, samples, observations, receipt


def identity(frame, ram):
    return frame, shelf.observed(ram), tuple(sorted(gap.terrain(ram).items()))


def established_contacts():
    receipt = carry.load(rebound.OUT / "carry.json")
    wanted = {name: row["contact"]["frame"] for name, row in receipt["witnessed"].items()}
    folder = rebound.OUT / "scout-001"
    assert carry.digest(folder / "trace.csv") == receipt["receipt"]["trace_sha256"]
    keys = {identity(frame, ram) for name, frame, ram in carry.observed(folder) if wanted.get(name) == frame}
    assert len(keys) == 12
    return keys


def exact_carry(name, history, observation, receipt, projection, limit):
    witness = carry.keep_movie(receipt, name, observation)
    frame, movie = witness["contact"]["frame"], ROOT / witness["path"]
    (root_frame, root_state, tiles), proof = gap.measure(frame, movie, receipt["trace_sha256"], history)
    current_check = model.camera_possible
    model.BRANCH, model.WIDTH = root_frame, gap.WIDTH
    model.camera_possible = lambda state, left: projection.permits(state, left, current_check)
    try:
        result = model.compare(name, root_state, tiles, limit=limit, joint=True)
    finally:
        model.camera_possible = current_check
    compact = gap.compact({}, {name: result})["results"][name]
    passed = None
    if result["qualifying"]:
        passed = dict(name=name, parent=witness["path"], frame=root_frame, endpoints=result["qualifying"])
    return proof, compact, passed


def arithmetic_result(projection):
    return dict(states=projection.states, reset_checks=projection.reset_checks,
                fallback=projection.fallback, limited=projection.limited)


def compare(histories, observations, receipt):
    old_roots = established_contacts()
    roots = {}
    for name, route in observations.items():
        if route["reason"] is not None:
            continue
        f = route["contact"]["frame"]
        roots.setdefault(identity(f, histories[name][f]), []).append(name)
    projection = refine.Projection()
    current_check = model.camera_possible
    eligible, screens = [], []
    for (frame, state, tile_key), names in roots.items():
        name = PRIMARY if PRIMARY in names else names[0]
        report = dict(names=names, representative=name, contact=observations[name]["contact"],
                      floor=observations[name]["floor"], kind=observations[name]["contact"]["kind"],
                      modeled_state=state._asdict())
        screens.append(report)
        if (frame, state, tile_key) in old_roots:
            report["outcome"] = "E378 contact state"
            continue
        remaining = shelf.CHECK - frame
        try:
            if projection.limited:
                raise refine.BoundLimit
            distance = projection.best(remaining, state.x - state.camera * refine.PIXEL,
                                       max(0, state.motion[0]), max(0, state.timer - 1))
        except refine.BoundLimit:
            projection.limited = True
            projection.fallback += 1
            if current_check(state, remaining):
                eligible.append((None, name, report))
            else:
                report["outcome"] = "original arithmetic rejection after limit"
            continue
        bound = None if distance == refine.NONE else state.x + distance
        report["x_bound"] = None if bound is None else bound / refine.PIXEL
        if bound is not None and bound >= shelf.TARGET:
            eligible.append((bound, name, report))
        else:
            report["outcome"] = "joint arithmetic rejection"
    eligible.sort(key=lambda entry: (entry[0] is None, -(entry[0] or 0), entry[1]))
    advances, passes = 0, []
    for i, (_, name, report) in enumerate(eligible):
        if i >= 4 or advances >= 4_000_000:
            report["outcome"] = "combined carry limit"
            continue
        proof, result, passed = exact_carry(name, histories[name], observations[name], receipt, projection,
                                            min(1_000_000, 4_000_000 - advances))
        advances += result["advances"]
        report.update(outcome="exact carry", control=proof, result=result)
        if passed:
            passes.append(passed)
    return dict(contacts=screens, exact_advances=advances, passes=passes, projection=arithmetic_result(projection))


def complete_remaining(histories, observations, receipt, earlier):
    undone = [row for row in earlier["contacts"] if row["outcome"] == "combined carry limit"]
    assert len(undone) == 5 and any(row["representative"] == PRIMARY for row in undone)
    assert all(row["contact"]["frame"] == 6787 for row in undone)
    assert earlier["exact_advances"] == 2928 and not earlier["passes"]
    projection = refine.Projection()
    advances, reports, passes = 0, [], []
    allowance = 4_000_000 - earlier["exact_advances"]
    for row in undone:
        name = row["representative"]
        report = dict(representative=name, prior_outcome=row["outcome"])
        reports.append(report)
        if advances == allowance:
            report["outcome"] = "combined advance limit"
            continue
        proof, result, passed = exact_carry(name, histories[name], observations[name], receipt, projection,
                                            min(1_000_000, allowance - advances))
        advances += result["advances"]
        report.update(outcome="exact carry", control=proof, result=result)
        if passed:
            passes.append(passed)
    return dict(contacts=reports, exact_advances=advances, allowance=allowance, passes=passes,
                projection=arithmetic_result(projection))


def pin(name, receipt, source_rows, play):
    witness = carry.keep_movie(receipt, name, {})
    source = ROOT / witness["path"]
    movie, folder = HERE / "candidates/low-phase-third-foot.fm2", OUT / "pinned-low-phase"
    if play:
        movie.parent.mkdir(exist_ok=True)
        if not movie.exists():
            shutil.copyfile(source, movie)
        if not folder.exists():
            environment = os.environ | {"QT_QPA_PLATFORM": "minimal", "SDL_VIDEODRIVER": "dummy"}
            subprocess.run([sys.executable, "-B", str(shelf.VERIFY), "--movie", str(movie),
                            "--out", str(folder), "--start", str(FIRST), "--end", str(END)],
                           cwd=ROOT, env=environment, check=True, stdout=sys.stderr)
    pinned, trace = carry.pin_samples(movie, folder)
    assert carry.digest(movie) == witness["sha256"] and pinned == source_rows
    return dict(path=str(movie.relative_to(HERE)), movie_sha256=witness["sha256"], trace_sha256=trace,
                matched_updates=len(pinned))


def compact_report(data):
    initial, remaining = data["carry"], data["remaining"]
    amended = {row["representative"]: row for row in remaining["contacts"]}
    contacts = []
    for initial_row in initial["contacts"]:
        row = initial_row | amended.get(initial_row["representative"], {})
        contact = row["contact"]
        summary = {key: row[key] for key in ("representative", "names", "outcome", "x_bound", "modeled_state") if key in row}
        summary["frame"] = contact["frame"]
        if "result" in row:
            carry_result = row["result"]
            summary["model"] = {key: carry_result[key] for key in (
                "complete", "interrupted", "advances", "peak", "last_layer", "outside_terrain",
                "mutable_head_contact", "qualifying",
            )}
            summary["control_moves"] = row["control"]["control_moves"]
            summary["control_stop"] = row["control"]["control_stop"]
        contacts.append(summary)
    priorities = (6781, 6782, 6787, 6788, 6789, 6790, 6791)
    keys = ("frame", "x", "y", "camera", "speed", "cached", "y_speed", "y_force", "y_fraction", "timer", "collision")
    primary_rows = [{key: row[key] for key in keys} for row in data["primary_rows"] if row["frame"] in priorities]
    donor = data["controls"].pop("donor_control")
    donor_control = [{key: row[key] for key in keys} for row in donor if row["frame"] in priorities]
    return dict(controls=data["controls"], donor_control=donor_control, receipt=data["receipt"], pin=data["pin"],
                reasons=data["reasons"], bump_tiles=data["bump_tiles"], primary_bump=data["primary"]["bump"],
                primary_rows=primary_rows, contacts=contacts,
                carry=[{key: item[key] for key in ("exact_advances", "passes", "projection")}
                       for item in (initial, remaining)])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("scout", "inspect", "carry", "pin", "remaining", "report"))
    args = parser.parse_args()
    result, histories, observations, receipt = scout(args.stage == "scout")
    if args.stage == "carry":
        result["carry"] = compare(histories, observations, receipt)
    if args.stage in ("remaining", "report"):
        initial = carry.load(OUT / "carry.json")
        assert initial["receipt"] == result["receipt"]
        if args.stage == "remaining":
            result = complete_remaining(histories, observations, receipt, initial["carry"])
        else:
            result["carry"] = initial["carry"]
            result["remaining"] = carry.load(OUT / "remaining.json")
    if args.stage in ("pin", "report"):
        assert [row["frame"] for row in observations[PRIMARY]["contacts"] if row["kind"] == "deep-east"] == [6788, 6789, 6790]
        result["pin"] = pin(PRIMARY, receipt, histories[PRIMARY], args.stage == "pin")
    if args.stage == "report":
        result = compact_report(result)
    print(json.dumps(result, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
