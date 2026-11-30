#!/usr/bin/env python3
"""Test the original NES gap-133 moving-lift, vine, and source approach."""

import argparse
from collections import Counter
import csv
from itertools import product
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys

HERE = Path(__file__).resolve().parent
EXP = HERE.parent
ROOT = EXP.parent
OUT = ROOT / "local/experiments/E552"
E479 = EXP / "E479-four-two-gap-133-restart"
MOVIE = E479 / "candidates/faster-gap-133-shore.fm2"
VERIFY = EXP / "E105-eight-four-nearer-fish/verify.py"
FIRST, ALLOCATION, NEAR_END, END = 6987, 7086, 7111, 7174
CAP, A, GAP = 40, 128, 133

sys.path.insert(0, str(EXP / "E320-four-two-fast-release-source"))
import carry
sys.path.insert(0, str(EXP / "E289-four-two-wide-source-brake"))
import brake
sys.path.insert(0, str(EXP / "E222-four-two-post-bridge-stop"))
from audit import GAME_DIR, GAME_SOURCE


def controls():
    expected = carry.load(E479 / "evidence.json")["pin"]
    samples, sha = carry.pin_samples(MOVIE, OUT.parent / "E479/fceux-gain")
    assert (carry.digest(MOVIE), sha) == (expected["movie_sha256"], expected["trace_sha256"])
    assert all(carry.digest(GAME_DIR / p) == sha for p, sha in GAME_SOURCE.items())
    assert (carry.x16(samples[7054]), samples[7054][0x57], gap(samples[7054])) == (17173, CAP, GAP)
    assert ground(samples[FIRST], 112) and samples[6988][0x0d] & A
    return samples, dict(movie_sha256=carry.digest(MOVIE), trace_sha256=sha,
                         source_hold=carry.pose(FIRST, samples[FIRST]), shore=carry.pose(7054, samples[7054]))


def actors(ram):
    return [(ram[0x16+i], ram[0x6e+i]*256+ram[0x87+i], ram[0xcf+i]) for i in range(6) if ram[0x0f+i]]


def source_plant(ram):
    return any(kind == 13 and x == 1352 for kind, x, _ in actors(ram))


def vine(ram):
    return bool(ram[0x398] and ram[0x14] and ram[0x1b] == 47)


def gap(ram):
    return carry.x16(ram)//16 - carry.camera(ram)


def ground(ram, y):
    return carry.live(ram) and (ram[0x1d], ram[0xce], ram[0x9f]) == (0, y, 0)


def lift(ram):
    x = carry.x16(ram)//16
    return ground(ram, ram[0xce]) and 938 <= x <= 972 and any(
        kind == 39 and at == 940 and abs(y - ram[0xce] - 32) <= 1 for kind, at, y in actors(ram))


def pace(f, ram, original):
    return carry.live(ram) and (ram[0x57], gap(ram), carry.x16(ram)) == (
        CAP, GAP, carry.x16(original[FIRST])+CAP*(f-FIRST))


def observe(f, ram):
    return dict(carry.pose(f, ram), x16=carry.x16(ram), actors=actors(ram), vine=vine(ram))


def terminal_floor(ram):
    return (ground(ram, 128) and 1332*16 <= carry.x16(ram) <= 1356*16 and gap(ram) == GAP
            and ram[0x490] == 255 and not ram[0x785] and not source_plant(ram)
            and ram[0x750:0x752] == bytes((47, 0)))


def batch(name, movie, first, end, plans, reference, budget, play):
    carry.OUT = OUT
    job = carry.job_for(movie, first, end, plans.items(), ((first, end),))
    assert job["limits"]["max_emulated_frames"] <= budget
    tapes, proof = carry.batch(name, movie, job, play)
    baseline = tapes.pop("baseline")
    assert all(baseline[f] == reference[f] for f in baseline.keys() & reference.keys())
    return tapes, proof


def routes(plans, end):
    return {name: carry.route(FIRST, end, recipe) for name, recipe in plans.items()}


def seek_vine(original, play):
    release, drop_proof = batch("bridge-drop", MOVIE, FIRST, 7020, routes({"release": ()}, 7020),
                                original, 7100, play)
    control = release["release"]
    dates = [f for f in range(7003, 7015) if lift(control[f-1]) and not control[f-1][0x0d] & A][:10]
    plans = {f"lift{f}-a{hold}": ((f, hold),)
             for f, hold in product(dates, (20, 22, 24, 26, 28, 30, 32, 36))}
    assert len(plans) <= 80
    vines, vine_proof = batch("vine", MOVIE, FIRST, ALLOCATION, routes(plans, ALLOCATION), original, 16000, play)
    choices, contacts = [], 0
    for name, tape in vines.items():
        ((launch, _),) = plans[name]
        assert all(tape[f] == control[f] for f in range(FIRST, launch))
        assert tape[launch][0x1d] == 1 and tape[launch][0x0d] & A
        f = next((f for f, ram in tape.items() if vine(ram)), None)
        if f is None:
            continue
        contacts += 1
        first_dry = next((f for f in range(7032, 7067) if ground(tape[f], 176)), None)
        if (first_dry and all(pace(f, ram, original) and not source_plant(ram) for f, ram in tape.items()
                              if f < 7067) and all(not source_plant(ram) for ram in tape.values())):
            choices.append((first_dry, f, name))
    founders, phases = [], set()
    for dry, bump, name in sorted(choices):
        if (dry, bump) not in phases:
            founders.append((dry, bump, name))
            phases.add((dry, bump))
        if len(founders) == 2:
            break
    return plans, vines, founders, dict(
        drop_receipt=trimmed(drop_proof), receipt=trimmed(vine_proof), launch_dates=dates,
        lift_support=[observe(f, control[f]) for f in (dates[0]-1, dates[-1]-1)] if dates else [],
        vine_contacts=contacts, plant_free_cap=len(choices),
        leaders=[dict(case=name, dry=observe(dry, vines[name][dry]), vine=observe(bump, vines[name][bump]))
                 for dry, bump, name in founders])


def trimmed(receipt):
    return {key: val for key, val in receipt.items() if key != "candidates"}


def seek_near(original, plans, vines, founders, play):
    own_plan, origins = {}, {}
    for dry, _, family in founders:
        tape = vines[family]
        dates = [f for f in range(7067, 7070) if f > dry and ground(tape[f-1], 176)]
        for f, held in product(dates, range(27, 33)):
            name = f"{family}-near{f}-a{held}"
            assert not tape[f-1][0x0d] & A
            own_plan[name] = plans[family] + ((f, held),)
            origins[name] = family
    rows, receipt = batch("near", MOVIE, FIRST, NEAR_END, routes(own_plan, NEAR_END), original, 12000, play)
    roots = {}
    for name, tape in rows.items():
        launch, _ = own_plan[name][-1]
        assert all(tape[f] == vines[origins[name]][f] for f in range(FIRST, launch))
        assert tape[launch][0x1d] == 1 and tape[launch][0x0d] & A
        dates = [f for f in range(7106, 7111) if ground(tape[f-1], 112)
                 and 1195*16 <= carry.x16(tape[f-1]) < 1215*16 and not tape[f-1][0x0d] & A
                 and pace(f-1, tape[f-1], original)]
        if dates:
            signature = tuple((f, tape[f-1][0x416], tape[f-1][0x705]) for f in dates[:2])
            roots.setdefault(signature, (name, dates[:2]))
    top = list(roots.values())[:3]
    return own_plan, rows, top, dict(receipt=trimmed(receipt), possible_roots=len(roots), leaders=top)


def seek_tall(original, near_plans, near, roots, play):
    plans, origins = {}, {}
    for parent, dates in roots:
        for f, held in product(dates, range(18, 25)):
            name = f"{parent}-tall{f}-a{held}"
            plans[name] = near_plans[parent] + ((f, held),)
            origins[name] = parent
    far, receipt = batch("tall", MOVIE, FIRST, END, routes(plans, END), original, 16000, play)
    outcomes, ground_roots = {}, {}
    for name, tape in far.items():
        f, _ = plans[name][-1]
        assert all(tape[k] == near[origins[name]][k] for k in range(FIRST, f))
        assert tape[f][0x0d] & A and tape[f][0x1d] == 1
        first = next((f for f in range(7154, 7168) if terminal_floor(tape[f])), None)
        cap_landing = first and all(pace(f, tape[f], original) for f in range(FIRST, first+1))
        plant_free = all(not source_plant(ram) for ram in tape.values())
        best = max((f for f in range(7154, END+1) if terminal_floor(tape[f]) and carry.camera(tape[f]) <= 1216),
                   key=lambda f: (carry.x16(tape[f]), -f), default=None)
        outcomes[name] = dict(jumps=plans[name], source_floor=observe(first, tape[first]) if first else None,
                              cap_landing=bool(cap_landing), plant_free=plant_free,
                              best_safe=observe(best, tape[best]) if best else None)
        if cap_landing and plant_free:
            ram = tape[first]
            sig = first, carry.x16(ram), brake.movement(ram)
            ground_roots.setdefault(sig, (name, first))
    selected = sorted(ground_roots.values(), key=lambda row: (row[1], row[0]))[:2]
    return far, receipt, selected, dict(receipt=trimmed(receipt), distinct_cap_ground_roots=len(ground_roots),
                                        leaders=selected, outcomes=outcomes)


def source_starts(far, tall_receipt, selected, play):
    eligible, batches = {}, []
    for i, (name, first_floor) in enumerate(selected):
        original = far[name]
        original_movie = OUT / "tall/candidates" / f"{name}.fm2"
        assert carry.digest(original_movie) == tall_receipt["candidates"][original_movie.name]
        start = first_floor-3
        plans = {f"f{f}-p{code}": carry.route(start, END, (), ((f, f, pad),))
                 for f, (code, pad) in product(range(first_floor-2, first_floor+1),
                                               enumerate(("........", carry.NEUTRAL, carry.BRAKE)))}
        label = f"source-prep{i+1}"
        rows, receipt = batch(label, original_movie, start, END, plans, original, 7500, play)
        batches.append(trimmed(receipt))
        for case, tape in [(name, original), *rows.items()]:
            if case in rows:
                edit = int(case.split("-")[0][1:])
                assert all(tape[f] == original[f] for f in range(start, edit))
                movie = OUT / label / "candidates" / f"{case}.fm2"
                assert carry.digest(movie) == receipt["candidates"][movie.name]
            else:
                movie = original_movie
            f = next((f for f in range(start, 7164) if terminal_floor(tape[f])), None)
            if f is None:
                continue
            ram = tape[f]
            assert carry.x16(ram) < 1348*16
            assert all(terminal_floor(tape[g]) for g in range(f, f+4))
            for g in range(f+1, f+4):
                before, after = tape[g-1], tape[g]
                move = brake.step(brake.movement(before), *brake.input_class(after[0x6fc], True, True))
                assert move == brake.movement(after) and carry.x16(after) == carry.x16(before)+move[0]
                assert carry.camera(after) == carry.x16(after)//16-GAP
            key = f, carry.x16(ram), brake.movement(ram)
            eligible.setdefault(key, (f"{label}/{case}", movie, tape))
    return eligible, batches


def earliest_entry(eligible):
    candidates, deadlines, evaluations = [], {}, 0
    for deadline in range(7167, 7171):
        results = {}
        for (f, _, _), (name, movie, rows) in eligible.items():
            brake.BRANCH, brake.DEADLINE, brake.MAX_EXTRA = f, deadline, 0
            calculation = brake.scan(rows)
            evaluations += calculation["evaluations"]
            assert evaluations <= 3_000_000
            results[name] = dict(start=observe(f, rows[f]), evaluations=calculation["evaluations"],
                                 entries=sum(row["entries"] for row in calculation["deadlines"]),
                                 leaders=calculation["leaders"])
            candidates.extend((lead["frame"], -lead["x"], name, lead, movie, f, rows[f])
                              for lead in calculation["leaders"])
        deadlines[deadline] = results
        if candidates:
            break
    candidates.sort(key=lambda c: c[:3])
    return candidates, dict(distinct_starts=len(eligible), evaluations=evaluations, deadlines=deadlines)


def write_movie(movie, edits, output):
    _, lines, indices, reference = carry.fm2.read_movie(movie)
    changes = [dict(frame=f, length=1, buttons=pad) for f, pad in edits]
    output.write_bytes(carry.fm2.edited_movie(lines, indices, {"edits": changes}))
    after = carry.fm2.read_movie(output)[3]
    assert len(reference) == len(after) and all(a[0::2] == b[0::2] for a, b in zip(reference, after))
    return output


def pin(movie, name, first, end, play):
    for platform in ("offscreen", "minimal"):
        folder = OUT / f"fceux-{name}-{platform}"
        if play and not folder.exists():
            subprocess.run([sys.executable, "-B", str(VERIFY), "--movie", str(movie), "--out", str(folder),
                            "--start", str(first), "--end", str(end)], cwd=ROOT, check=False, stdout=sys.stderr,
                           env=dict(os.environ, QT_QPA_PLATFORM=platform, SDL_VIDEODRIVER="dummy"))
        mark = folder / "validation.json"
        if mark.exists() and carry.load(mark)["status"] == "complete":
            rows, sha = carry.pin_samples(movie, folder)
            return rows, dict(archive=folder.name, movie_sha256=carry.digest(movie), trace_sha256=sha)
    raise RuntimeError(f"No complete original-start replay for {name}")


def entry_replay(candidate, play):
    f, _, name, lead, movie, branch, ram = candidate
    filename = f"gap133-entry-{f}"
    edited = write_movie(movie, enumerate(lead["pads"], branch+1), OUT / f"{filename}.fm2")
    pinned, proof = pin(edited, filename, branch, 7248, play)
    assert pinned[branch] == ram
    at = pinned[f]
    assert (at[0x0e], at[0x6ff], carry.x16(at)/16, carry.camera(at)) == (3, 0, lead["x"], lead["camera"])
    descent = [pinned[date] for date in range(f, f+49)]
    assert all(r[0x0e] == 3 and r[0x75f] == 3 for r in descent)
    assert all(r[0x750:0x752] == bytes((47, 0)) and carry.camera(r) == lead["camera"] for r in descent)
    room = next(date for date, r in pinned.items() if date > f and carry.live(r) and carry.camera(r) == 0
                and r[0x750:0x752] == bytes((47, 0)))
    assert all(r[0x750:0x752] == bytes((47, 0)) for date, r in pinned.items() if f <= date <= room)
    selected = HERE / "candidates/gap133-intended-source.fm2"
    if play and not selected.exists():
        selected.parent.mkdir(exist_ok=True)
        shutil.copyfile(edited, selected)
    assert carry.digest(selected) == proof["movie_sha256"]
    result = dict(case=name, movie=selected.relative_to(HERE).as_posix(), latch=observe(f, at),
                  intended_room=observe(room, pinned[room]), descent_samples=len(descent), **proof)
    prior = pinned[f-1]
    if terminal_floor(prior) and 1348*16 <= carry.x16(prior) < 1350*16 and prior[0x6ff]:
        early_name = f"gap133-early-down-{f-1}"
        early_movie = write_movie(edited, ((f-1, carry.DOWN), (f, carry.RIGHT)), OUT / f"{early_name}.fm2")
        early, extra = pin(early_movie, early_name, branch, 7248, play)
        assert all(early[g] == pinned[g] for g in range(branch, f-1))
        broken = next((g for g, r in early.items() if g >= f-1 and r[0x750:0x752] != bytes((47, 0))), None)
        moved = next((g for g, r in early.items() if g >= f-1 and carry.camera(r) > 1216), None)
        result["earlier_down"] = dict(saved=[observe(g, early[g]) for g in range(f-1, f+3)],
                                      first_over_camera=moved, first_wrong_destination=broken,
                                      wrong_destination=observe(broken, early[broken]) if broken else None, **extra)
    return result


def run(play, entry):
    original, anchor = controls()
    vine_plans, vine_rows, prefixes, vine_result = seek_vine(original, play)
    result = dict(control=anchor, vine=vine_result)
    if prefixes:
        near_plans, near_rows, roots, near_result = seek_near(original, vine_plans, vine_rows, prefixes, play)
        result["near"] = near_result
        if roots:
            far, receipt, selected, result["tall"] = seek_tall(original, near_plans, near_rows, roots, play)
            if selected:
                starts, prep_receipts = source_starts(far, receipt, selected, play)
                candidates, report = earliest_entry(starts)
                result["entry"] = dict(prep=prep_receipts, **report)
                if candidates and entry:
                    result["entry"]["pinned"] = entry_replay(candidates[0], play)
    return result


def write_rows(outcomes):
    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerow(("trial", "cap_landing", "plant_free", "first_source_foot", "source_foot_x16",
                     "best_safe_frame", "best_safe_x16", "camera"))
    for name, row in outcomes.items():
        first, best = row["source_floor"] or {}, row["best_safe"] or {}
        writer.writerow((name, row["cap_landing"], row["plant_free"], first.get("frame"), first.get("x16"),
                         best.get("frame"), best.get("x16"), best.get("camera")))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--play", action="store_true")
    parser.add_argument("--entry", action="store_true", help="Verify the earliest exact source recipe from power-on.")
    parser.add_argument("--csv", action="store_true", help="Write the measured tall-to-source trials.")
    args = parser.parse_args()
    report = run(args.play, args.entry)
    tall = report.get("tall", {})
    outcomes = tall.pop("outcomes", {})
    if args.csv:
        write_rows(outcomes)
    else:
        if outcomes:
            tall["cap_landings_by_frame"] = dict(sorted(Counter(row["source_floor"]["frame"]
                                                   for row in outcomes.values() if row["cap_landing"]).items()))
            tall["leader_observations"] = {name: outcomes[name] for name, _ in tall["leaders"]}
        print(json.dumps(report, indent=2))
