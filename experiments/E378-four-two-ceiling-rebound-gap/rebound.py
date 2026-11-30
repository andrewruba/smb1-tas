#!/usr/bin/env python3
"""Check the first upper-gap ceiling rebound and exact shelf continuations."""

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
sys.path.insert(0, str(ROOT / "experiments/E366-four-two-upper-gap-steering"))
import upper


gap, carry, shelf, model = upper.gap, upper.carry, upper.shelf, upper.model
FIRST, END = 6762, 6790
MOVIE, ARCHIVE = upper.MOVIE, upper.TRACE
OUT = ROOT / "local/experiments/E378"
carry.OUT = OUT
PRIMARY = "primary-rebound"
LEFT, B, RB = carry.BRAKE, carry.NEUTRAL, carry.RIGHT
ROW, COLUMN = 80, 432
BRAKES = ((), ((6783, 6783, LEFT),), ((6784, 6784, LEFT),),
          ((6782, 6783, LEFT),), ((6783, 6784, LEFT),))


def controls():
    rows, trace = carry.pin_samples(MOVIE, ARCHIVE)
    assert carry.digest(MOVIE) == upper.MOVIE_SHA
    for f, x, c, force in ((6762, 413.0625, 301, 172), (6763, 415.5625, 303, 144)):
        ram = rows[f]
        assert (carry.x16(ram) / 16, carry.camera(ram), ram[0x705]) == (x, c, force)
        assert (ram[0xCE], ram[0x57], ram[0x700], ram[0x6FC], ram[0x784], ram[0x3EE]) == (112, 40, 40, 65, 0, 0)
    tiles = gap.terrain(rows[FIRST])
    assert tiles[COLUMN, ROW] == 0x52
    assert [tiles[x, 144] for x in (448, 464, 480)] == [0x5A, 0, 0x52]
    return rows, dict(movie_sha256=upper.MOVIE_SHA, trace_sha256=trace,
                      root=carry.pose(FIRST, rows[FIRST]))


def schedules():
    for launch, hold, (index, brakes) in product(range(6763, 6766), (7, 8, 9), enumerate(BRAKES)):
        yield f"j{launch}-a{hold}-b{index}", carry.route(FIRST, END, [(launch, hold)], brakes)
    yield PRIMARY, carry.route(FIRST, END, [(6764, 8)], ((6783, 6784, LEFT), (6786, 6786, LEFT), (6787, 6788, B)))


def inspect_bump(samples, frame):
    before, now = samples[frame - 1], samples[frame]
    if now[0x784] != 16:
        return None
    slot = before[0x3EE] & 1
    x = carry.x16(now) // 16
    head_column = (x + 8) & ~15
    head_row = (now[0xCE] + 18) & ~15
    prior = gap.terrain(before)
    actual = gap.terrain(now)
    # The loaded X432 block is in the second block-buffer page.
    column_address = 0xD0 + COLUMN // 16 % 16
    slot_values = tuple(now[addr + slot] for addr in (0x26, 0x03E4, 0x03E6, 0x03E8))
    valid = (head_column, head_row, prior.get((head_column, head_row)), actual.get((head_column, head_row)), now[0x9F]) == (
        COLUMN, ROW, 0x52, 0x23, 0,
    ) and slot_values == (0x01, ROW - 32, column_address, 0x52) and now[0x3EE] == slot ^ 1
    return dict(frame=frame, tile=[head_column, head_row], slot=slot, slot_values=slot_values,
                changed=valid, pose=carry.pose(frame, now))


def observed_route(samples):
    bumped = next((b for f in range(FIRST + 1, END + 1) if (b := inspect_bump(samples, f)) is not None), None)
    if not bumped or not bumped["changed"]:
        return dict(bump=bumped, reason="ceiling or block slot", contact=None)
    first = next((f for f in range(bumped["frame"] + 1, END + 1) if samples[f][0xCE] >= 112), None)
    if first is None:
        return dict(bump=bumped, reason="fall never reaches gap", contact=None)
    raw = samples[first]
    shallow = carry.pose(first, raw)
    if raw[0x1D] == 0 or not 112 <= raw[0xCE] <= 116 or not 461 <= shallow["x"] < 468:
        return dict(bump=bumped, shallow=shallow, reason="first shallow fall misses gap", contact=None)
    if not carry.live(raw):
        return dict(bump=bumped, shallow=shallow, reason="shallow fall not live", contact=None)
    for frame in range(first + 1, 6788):
        ram = samples[frame]
        if not carry.live(ram) or ram[0x750:0x752] != bytes((47, 0)):
            break
        state = shelf.observed(ram)
        kind = upper.classify(state, gap.terrain(ram))
        if kind == "deep-west":
            floor = next((f for f in range(frame + 1, END + 1) if samples[f][0x1D] == 0 and samples[f][0xCE] == 128), None)
            return dict(bump=bumped, shallow=shallow, contact=carry.pose(frame, ram),
                        floor=carry.pose(floor, samples[floor]) if floor is not None else None)
        if (state.state == 0 and state.y == 112) or state.timer == 16:
            break
    return dict(bump=bumped, shallow=shallow, reason="first X480 deep foot too late or absent", contact=None)


def scout(play):
    archive, proof = controls()
    job = carry.job_for(MOVIE, FIRST, END, list(schedules()), ((FIRST, END),))
    assert len(job["trials"]) == 46 and job["limits"]["max_emulated_frames"] <= 9000
    samples, receipt = carry.batch("scout-001", MOVIE, job, play)
    assert samples.pop("baseline") == {f: archive[f] for f in range(FIRST, END + 1)}
    observations = {name: observed_route(rows) for name, rows in samples.items()}
    valid = {name: row for name, row in observations.items() if row["contact"] is not None}
    counts = Counter(row["reason"] for row in observations.values() if "reason" in row)
    return dict(controls=proof, receipt={k: v for k, v in receipt.items() if k != "candidates"},
                primary=observations[PRIMARY], all_expected_bumps=sum(bool((row.get("bump") or {}).get("changed"))
                                                                     for row in observations.values()),
                excluded=dict(counts), witnessed={name: carry.keep_movie(receipt, name, row) for name, row in valid.items()})


def confirmed_primary(observed):
    assert observed["contact"] and observed["floor"]
    for label, wanted in (("shallow", (6784, 467.875, 114, 355, 38)),
                          ("contact", (6785, 469.3125, 118, 358, 0)),
                          ("floor", (6788, 470.25, 128, 358, 0))):
        row = observed[label]
        assert tuple(row[k] for k in ("frame", "x", "y", "camera", "speed")) == wanted
    assert observed["bump"]["frame"] == 6771 and observed["bump"]["pose"]["y"] == 76


def candidates(observed, histories):
    confirmed_primary(observed["primary"])
    eligible, unique = [], set()
    ordered = sorted(observed["witnessed"].items(), key=lambda entry: (
        entry[0] != PRIMARY, entry[1]["contact"]["frame"], -entry[1]["contact"]["x"], entry[1]["contact"]["camera"],
    ))
    for name, row in ordered:
        frame = row["contact"]["frame"]
        ram = histories[name][frame]
        pose = shelf.observed(ram)
        if (frame, pose) in unique:
            continue
        unique.add((frame, pose))
        eligible.append((name, row, frame, pose))
    picks = eligible[:3]
    if len(eligible) > 3:
        picks.append(min(eligible[3:], key=lambda entry: (entry[3].camera, entry[2], -entry[3].x)))
    return picks


def exact(observed):
    histories = {name: {} for name in observed["witnessed"]}
    for name, frame, ram in carry.observed(OUT / "scout-001"):
        if name in histories:
            histories[name][frame] = ram
    results = []
    for name, row, frame, pose in candidates(observed, histories):
        start, control = gap.measure(frame, ROOT / row["path"], observed["receipt"]["trace_sha256"], histories[name])
        assert start[1] == pose
        result = gap.compact({}, {name: gap.compare(name, start)})["results"][name]
        results.append(dict(name=name, origin=row, control=control, result=result))
    return results


def pin(observed, play):
    confirmed_primary(observed["primary"])
    primary = observed["witnessed"][PRIMARY]
    source = ROOT / primary["path"]
    assert carry.digest(source) == primary["sha256"]
    movie, folder = HERE / "candidates/ceiling-rebound.fm2", OUT / "pinned-rebound"
    if play:
        movie.parent.mkdir(exist_ok=True)
        if not movie.exists():
            shutil.copyfile(source, movie)
        if not folder.exists():
            environment = os.environ | {"QT_QPA_PLATFORM": "minimal", "SDL_VIDEODRIVER": "dummy"}
            subprocess.run([sys.executable, "-B", str(shelf.VERIFY), "--movie", str(movie),
                            "--out", str(folder), "--start", str(FIRST), "--end", str(END)],
                           cwd=ROOT, env=environment, check=True, stdout=sys.stderr)
    rows, trace = carry.pin_samples(movie, folder)
    assert carry.digest(movie) == primary["sha256"]
    native = {f: ram for name, f, ram in carry.observed(OUT / "scout-001") if name == PRIMARY}
    assert rows == native
    return dict(path=str(movie.relative_to(HERE)), movie_sha256=primary["sha256"], trace_sha256=trace,
                matched_updates=len(rows))


def report():
    observed = carry.load(OUT / "carry.json")
    final = carry.load(OUT / "remaining.json")
    refined = carry.load(OUT / "refined.json")
    assert len(final["states"]) == 12 and refined["result"]["complete"]
    asserted_pin = pin(observed, False)
    witness_ids = {name: dict(path=row["path"], sha256=row["sha256"], contact=row["contact"], floor=row["floor"])
                   for name, row in observed["witnessed"].items()}
    return observed | dict(witnessed=witness_ids, pinned=asserted_pin, refined=refined, remaining=final)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("scout", "inspect", "carry", "pin", "report"))
    args = parser.parse_args()
    if args.stage == "report":
        print(json.dumps(report(), indent=2, sort_keys=True))
        return
    data = scout(args.stage == "scout")
    if args.stage == "carry":
        data["carry"] = exact(data)
    if args.stage == "pin":
        data["pinned"] = pin(data, True)
    print(json.dumps(data, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
