#!/usr/bin/env python3
"""Measure stock NES wide source-pipe landings from capped air phases."""

from importlib.util import module_from_spec, spec_from_file_location
from itertools import product
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = ROOT / "local/experiments/E566"
E289 = HERE.parent / "E289-four-two-wide-source-brake"
E557 = HERE.parent / "E557-four-two-wide-preentry-maturity"
E559 = HERE.parent / "E559-four-two-tall-rehop-source-phase"
PARENT = OUT.parent / "E559/wide-native-start.fm2"
EARLY, SUPPORT, END, LIMIT = 7067, 7151, 7153, 8_000_000

spec = spec_from_file_location("e566_brake", E557 / "maturity.py")
maturity = module_from_spec(spec)
spec.loader.exec_module(maturity)
brake, carry = maturity.brake, maturity.carry


def masks(movie):
    _, lines, indices, _ = carry.fm2.read_movie(movie)
    return [lines[index].split(b"|")[2].decode("ascii").replace(" ", ".") for index in indices]


def original_start():
    for platform in ("offscreen", "minimal"):
        folder = OUT / f"parent-{platform}"
        if not folder.exists():
            OUT.mkdir(parents=True, exist_ok=True)
            subprocess.run([sys.executable, "-B", str(maturity.VERIFY), "--movie", str(PARENT),
                            "--out", str(folder), "--start", str(EARLY), "--end", str(END)],
                           cwd=ROOT, check=False, stdout=sys.stderr,
                           env=dict(os.environ, QT_QPA_PLATFORM=platform, SDL_VIDEODRIVER="dummy"))
        receipt = folder / "validation.json"
        if receipt.is_file() and carry.load(receipt)["status"] == "complete":
            return carry.pin_samples(PARENT, folder)
    raise RuntimeError("The wide parent did not finish its original-start replay")


def dry(row):
    return (carry.live(row) and row[0x754] == 1 and row[0x704] == 0 and row[0x490] == 255
            and row[0x785] == 0 and row[0x750:0x752] == bytes((47, 0))
            and not any(row[0xf+i] and 1300 <= row[0x6e+i]*256 + row[0x87+i] <= 1375 for i in range(6)))


def controls():
    old = carry.load(E559 / "evidence.json")["controls"]["wide_transfer"]
    recorded, sha = carry.pin_samples(PARENT, OUT.parent / "E559/fceux-wide-native-start")
    assert (carry.digest(PARENT), sha) == (old["movie_sha256"], old["trace_sha256"])
    wide = E289 / "candidates/wide-camera-entry.fm2"
    assert carry.fm2.read_movie(wide)[3][6584:7940] == carry.fm2.read_movie(PARENT)[3][6584:7940]
    actual, fresh = original_start()
    assert all(recorded[f] == actual[f] for f in recorded.keys() & actual.keys())
    terrain = maturity.recovery.terrain(actual[SUPPORT])
    assert (terrain[(1344, 160)], terrain[(1360, 160)]) == (16, 17)
    assert all(dry(actual[f]) and maturity.recovery.terrain(actual[f]) == terrain for f in range(7149, END+1))
    return actual, terrain, dict(movie_sha256=carry.digest(PARENT), trace_sha256=fresh,
                                 archived_trace_sha256=sha, matched_samples=END-min(recorded)+1,
                                 start=carry.pose(SUPPORT, actual[SUPPORT]))


def coast_rows(samples):
    found = []
    for f in range(EARLY+1, SUPPORT):
        old, new = samples[f-1], samples[f]
        if old[0x1d] not in (1, 2) or new[0x6fc] & 3 != 1:
            continue
        if not all(row[0x33] == row[0x45] == 1 and row[0x57] == row[0x700] == 40
                   and row[0x490] == 255 and row[0x704] == 0 for row in (old, new)):
            continue
        before, after = brake.movement(old), brake.movement(new)
        coast = brake.step(before, *brake.input_class(new[0x6fc] & ~1, False, False))
        if (after[1] - before[1]) % 256 == 228 and (coast[:1]+coast[2:]) == (after[:1]+after[2:]):
            assert coast[1] == before[1] and carry.x16(new) - carry.x16(old) == 40
            found.append(f)
    assert len(found) >= 63, found
    return found[-63:]


def prepare(stock, terrain):
    dates = coast_rows(stock)
    start = dates[0]-1
    named, labels = {}, {}
    pads = masks(PARENT)
    for coast, right in product(range(64), (False, True)):
        skip = set(dates[-coast:]) if coast else set()
        change = {f: "." + pads[f-1][1:] for f in skip}
        if right:
            change[SUPPORT] = "R.....B."
        tag = f"c{coast:02d}-{'right' if right else 'inherited'}"
        named[tag] = tuple(change.get(f, pads[f-1]) for f in range(start+1, END+1))
        labels[tag] = coast
    carry.OUT = OUT
    job = carry.job_for(PARENT, start, END, named.items(), ((start, END),))
    assert job["limits"]["max_emulated_frames"] <= 21_000
    tapes, receipt = carry.batch("wide-landing-forces", PARENT, job, True)
    assert all(stock[f] == row for f, row in tapes.pop("baseline").items())
    assert tapes["c00-inherited"][END] == stock[END]
    old_foot = carry.load(E557 / "evidence.json")["controls"]["E435"]["poses"][str(SUPPORT)]
    matched_foot = carry.pose(SUPPORT, tapes["c01-inherited"][SUPPORT])
    assert all(matched_foot[key] == old_foot[key] for key in
               ("x", "y", "camera", "separation", "speed", "force", "facing", "moving", "state"))

    prelanding, seeds, skipped = set(), {}, {}
    match_count = 0
    for tag, rows in tapes.items():
        for f in range(start, SUPPORT):
            assert (carry.x16(rows[f]), carry.camera(rows[f]), maturity.recovery.vstate(rows[f])) == (
                carry.x16(stock[f]), carry.camera(stock[f]), maturity.recovery.vstate(stock[f])), (tag, f)
            assert rows[f][0x57] == stock[f][0x57], (tag, f)
        phase = brake.movement(rows[SUPPORT-1])[1]
        assert phase == (brake.movement(stock[SUPPORT-1])[1] - 228*labels[tag]) % 256
        prelanding.add(phase)

        footing = rows[SUPPORT]
        gap = carry.x16(footing)//16 - carry.camera(footing)
        if not (all(dry(rows[f]) and maturity.recovery.terrain(rows[f]) == terrain for f in range(SUPPORT, END+1))
                and (footing[0x1d], footing[0xce], gap) == (0, 128, 133)
                and footing[0x57] in (39, 40)):
            skipped[tag] = carry.pose(SUPPORT, footing)
            continue
        for f in range(SUPPORT+1, END+1):
            old, new = rows[f-1], rows[f]
            after = brake.step(brake.movement(old), *brake.input_class(new[0x6fc], True, True))
            assert after == brake.movement(new) and carry.x16(old) + after[0] == carry.x16(new)
            match_count += 1
        key = carry.x16(footing), brake.movement(footing)
        seeds.setdefault(key, (tag, rows))
    assert len(prelanding) == 64
    return seeds, receipt, dict(coast_dates=dates, native_steps=receipt["advances"],
                                trials=receipt["trials"], trace_sha256=receipt["trace_sha256"],
                                matched_e435_foot=matched_foot,
                                matched_ground_steps=match_count, prelanding_phases=len(prelanding),
                                accepted_tapes=len(tapes)-len(skipped), distinct_landings=len(seeds),
                                excluded=skipped)


def comparisons(seeds):
    previous = carry.load(E557 / "evidence.json")
    stock_wider = tuple(previous["reference_score"])
    narrow = previous["pinned"]["points"]
    matched_narrow = (-7161, -7160, round(16*narrow["7159"]["x"]), -narrow["7159"]["speed"],
                      round(16*narrow["7160"]["x"]), -narrow["7160"]["speed"],
                      round(16*narrow["7161"]["x"]), -narrow["7161"]["speed"])
    comparators = {1216: stock_wider, 1215: matched_narrow}
    report, best, moves = {}, {}, 0
    for limit, bound in comparators.items():
        found, leaders = {}, {}
        for name, rows in seeds.values():
            winners, stats = maturity.scan(rows, limit)
            moves += stats["moves"]
            assert moves <= LIMIT
            found[name] = {date: layer["latches"] for date, layer in stats["layers"].items() if layer["latches"]}
            for date, recipe in winners.items():
                if date not in leaders or recipe[0] > leaders[date][1][0]:
                    leaders[date] = name, recipe, rows
                if recipe[0] > bound and (limit not in best or recipe[0] > best[limit][1][0]):
                    best[limit] = name, recipe, rows
        report[limit] = dict(comparator=bound, qualifying=found,
                             leaders={date: dict(case=name, **maturity.projection(recipe))
                                      for date, (name, recipe, _) in leaders.items()})
    return best, dict(checks=moves, camera=report)


def missing_position(seeds):
    brake.BRANCH, brake.DEADLINE, brake.MAX_EXTRA = SUPPORT, 7160, 32
    brake.pace_possible.cache_clear()
    work, footing = 0, None
    smallest = None
    for name, rows in seeds.values():
        report = brake.scan(rows)
        work += report["evaluations"]
        assert work <= LIMIT
        latest = report["deadlines"][-1]
        assert latest["entries"] == 0
        extra = latest["extra_pixels"]
        if extra is not None and (smallest is None or (extra, name) < smallest):
            smallest = extra, name
            footing = carry.pose(SUPPORT, rows[SUPPORT])
    closest = None
    if smallest is not None:
        extra, name = smallest
        closest = dict(extra_pixels=extra, phase=name, footing=footing)
    return dict(checks=work, grant_pixels=2, closest=closest)


def verify(improvement, receipt):
    limit, (name, recipe, rows) = improvement
    parent = OUT / receipt["batch"] / "candidates" / f"{name}.fm2"
    assert carry.digest(parent) == receipt["candidates"][parent.name]
    maturity.OUT = OUT
    movie, proof = maturity.replay(f"camera-{limit}", parent, rows, recipe, limit)
    kept = HERE / "candidates" / f"wide-force-{limit}.fm2"
    kept.parent.mkdir(exist_ok=True)
    shutil.copyfile(movie, kept)
    date = -recipe[0][0]
    original = carry.fm2.read_movie(parent)[3]
    after = carry.fm2.read_movie(kept)[3]
    assert after[:SUPPORT] == original[:SUPPORT] and after[max(date,7161):] == original[max(date,7161):]
    return dict(movie=kept.relative_to(HERE).as_posix(), camera_limit=limit, case=name, **proof)


def run():
    stock, terrain, anchored = controls()
    seeds, receipt, native = prepare(stock, terrain)
    best, computed = comparisons(seeds)
    result = dict(controls=anchored, native=native, exact=computed)
    if best:
        selected = min(best.items(), key=lambda item: (-item[1][1][0][0], item[0]))
        result["pinned"] = verify(selected, receipt)
    if all(7160 not in report["leaders"] for report in computed["camera"].values()):
        result["position_needed_7160"] = missing_position(seeds)
    return result


if __name__ == "__main__":
    print(json.dumps(run(), indent=2))
