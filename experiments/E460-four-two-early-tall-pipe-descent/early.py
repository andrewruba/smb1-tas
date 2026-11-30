#!/usr/bin/env python3
"""Replay an earlier running jump on Mario's plant-free NES 4-2 route."""

from collections import Counter
import importlib.util
from itertools import product
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = ROOT / "local/experiments/E460"
PREVIOUS = HERE.parent / "E455-four-two-descending-source-phase/descent.py"
spec = importlib.util.spec_from_file_location("descent", PREVIOUS)
descent = importlib.util.module_from_spec(spec)
spec.loader.exec_module(descent)
contact, carry, recovery = descent.contact, descent.carry, descent.recovery
carry.OUT = OUT
MOVIE = contact.MOVIE
BRANCH, CLEAR, ROOT_FRAME, GATE, END = 7057, 7112, 7146, 7160, 7163
descent.BRANCH = BRANCH
PADS = (carry.RIGHT, carry.BRAKE, carry.NEUTRAL, "R.......")


def source_plant(ram):
    return any(ram[0x0f + slot] and ram[0x16 + slot] == 13 and
               ram[0x6e + slot] * 256 + ram[0x87 + slot] == 1352
               for slot in range(6))


def donor():
    path = OUT.parent / "E445/far-001"
    report = carry.load(path / "run.json")
    tape = path / "candidates/2-j7098-a20-p65.fm2"
    trace = path / "trace.csv"
    assert report["status"] == "complete" and report["counters"]["control_replays"] == 1
    assert report["candidate_sha256"][tape.name] == carry.digest(tape)
    assert report["outputs_sha256"][trace.name] == carry.digest(trace)
    samples = {f: ram for name, f, ram in carry.observed(path) if name == tape.stem and 7097 <= f <= 7153}
    assert (carry.x16(samples[7097]), samples[7097][0xce], samples[7097][0x1d]) == (19284, 112, 0)
    assert (carry.x16(samples[7098]), samples[7098][0xce], samples[7098][0x1d]) == (19324, 107, 1)
    assert source_plant(samples[7152])
    return dict(movie_sha256=carry.digest(tape), trace_sha256=carry.digest(trace),
                samples=[contact.point(f, samples[f]) for f in (7097, 7098, 7109, 7146, 7152)],
                source_plant=True)


def schedule(near, held, tall, prep, jump, end):
    return carry.route(BRANCH, end, ((near, held), (tall, min(jump, end - tall + 1))),
                       ((tall - 1, tall - 1, PADS[prep]),))


def clearance(pinned, unbraked):
    cases = {}
    for near, held, tall, prep in product(range(7058, 7061), range(25, 33), range(7097, 7100), range(len(PADS))):
        cases[f"n{near}-a{held}-t{tall}-p{prep}"] = near, held, tall, prep
    capture = ((BRANCH, BRANCH), (7096, CLEAR))
    samples, receipt = descent.run("early-clearance-001", CLEAR,
                                   ((label, schedule(*spec, 20, CLEAR)) for label, spec in cases.items()),
                                   capture, pinned, 24_000)
    del receipt["candidates"]
    roots = {launch: {} for launch in range(7097, 7100)}
    fresh = Counter()
    for label, trace in samples.items():
        near, held, launch, prep = cases[label]
        grounded, rising = trace[launch - 1], trace[launch]
        if not (grounded[0xce] == 112 and grounded[0x1d] == 0 and rising[0x1d] == 1
                and carry.signed(rising[0x9f]) < 0):
            continue
        fresh[launch] += 1
        end = trace[CLEAR]
        if not all(descent.normal(ram) and ram[0x785] == 0 for ram in trace.values()):
            continue
        if not (carry.x16(end) >= carry.x16(unbraked[CLEAR]) - 16 and
                carry.x16(end) // 16 - carry.camera(end) == 131):
            continue
        key = carry.x16(end), carry.signed(end[0x57]), end[0x705], end[0x33], end[0x45]
        roots[launch].setdefault(key, dict(label=label, parameters=cases[label],
                                          clearance=contact.point(CLEAR, end), force=end[0x705]))
    selected = [group[key] for group in roots.values() for key in sorted(group, reverse=True)[:3]]
    return selected, dict(receipt=receipt, fresh=dict(fresh), retained={f: len(group) for f, group in roots.items()},
                          selected=selected)


def replay(clearances, pinned, unbraked):
    cases = {f"{row['label']}-a{jump}": (*row["parameters"], jump)
             for row in clearances for jump in range(12, 41)}
    capture = ((BRANCH, BRANCH), (7096, 7099), (7108, CLEAR), (ROOT_FRAME, END))
    samples, receipt = descent.run("source-descent-001", END,
                                   ((label, schedule(*spec, END)) for label, spec in cases.items()),
                                   capture, pinned, 36_000)
    stops, roots, useful = Counter(), {}, {}
    best_support, best_by_launch, best_gap = None, {}, None
    for label, trace in samples.items():
        date = next((f for f in range(ROOT_FRAME, GATE + 1) if descent.normal(trace[f]) and trace[f][0x785] == 16), None)
        if date is not None:
            stops[date] += 1
        for frame in range(ROOT_FRAME, GATE + 1):
            ram = trace[frame]
            if not descent.normal(ram) or carry.camera(ram) > contact.CAMERA:
                continue
            point = contact.point(frame, ram) | {"label": label}
            if ram[0xce] == 128 and ram[0x1d] == 0:
                rank = lambda row: (row["x16"], -row["frame"], row["speed"])
                launch = cases[label][2]
                if best_support is None or rank(point) > rank(best_support):
                    best_support = point
                if launch not in best_by_launch or rank(point) > rank(best_by_launch[launch]):
                    best_by_launch[launch] = point
            if point["separation"] >= 132:
                if best_gap is None or point["x16"] > best_gap["x16"]:
                    best_gap = point
                if point["x16"] + contact.foot_reach(max(0, point["speed"]), GATE - frame) >= contact.MOUTH:
                    useful.setdefault(label, point)
        ram = trace[ROOT_FRAME]
        if (descent.normal(ram) and ram[0x785] == 0 and carry.signed(ram[0x9f]) >= 0
                and carry.x16(ram) >= carry.x16(unbraked[ROOT_FRAME]) - 16):
            roots.setdefault(recovery.state(ram), (label, trace))
    report = dict(first_source_stops=dict(stops), camera_safe_support=best_support, best_by_launch=best_by_launch,
                  camera_gap_132=best_gap, on_pace_gap_132=list(useful.values()), observed_roots=len(roots))
    return samples, receipt, roots, report


def screen(roots, unbraked):
    terrain = recovery.terrain(unbraked[ROOT_FRAME])
    collision = recovery.collision_model(terrain)
    distinct = {7098: {}, 7099: {}}
    for state in sorted(roots, key=lambda row: (-row[0], -row[2], row[-1])):
        label, trace = roots[state]
        assert all(not trace[f][0x3a1] and not trace[f][0x723] and recovery.terrain(trace[f]) == terrain
                   for f in range(ROOT_FRAME, GATE + 1))
        assert all(recovery.check_pair(trace[f - 1], trace[f], collision) is not None
                   for f in range(ROOT_FRAME + 1, GATE + 1))
        launch = int(label.split("-")[2][1:])
        distinct[launch].setdefault(state[-1][:3], (state, label))
    recovery.FIRST, recovery.MAX_ADVANCES = ROOT_FRAME, 6_000_000
    recovery.future_reach = contact.foot_reach
    results = []
    for group in distinct.values():
        choices = sorted(group.values(), key=lambda pair: pair[0][-1])
        indices = sorted({0, len(choices) // 2, len(choices) - 1}) if choices else []
        for index in indices:
            state, label = choices[index]
            results.append(dict(label=label, root=state, model=recovery.screen({state: label}, collision)))
    return results


def pin_witness(samples, receipt):
    label = next((name for name in samples if name.endswith("-t7098-p0-a20")), None)
    if label is None:
        return None
    assert not source_plant(samples[label][7152])
    folder = OUT / "fceux-7098-clearance"
    tape = OUT / receipt["batch"] / "candidates" / f"{label}.fm2"
    assert carry.digest(tape) == receipt["candidates"][tape.name]
    if not folder.exists():
        verify = HERE.parent / "E105-eight-four-nearer-fish/verify.py"
        subprocess.run([sys.executable, "-B", str(verify), "--movie", str(tape), "--out", str(folder),
                        "--start", str(BRANCH), "--end", str(END)], cwd=ROOT, check=True,
                       stdout=sys.stderr, env=dict(os.environ, QT_QPA_PLATFORM="minimal", SDL_VIDEODRIVER="dummy"))
    pin, digest = carry.pin_samples(tape, folder)
    assert all(pin[f] == ram for f, ram in samples[label].items())
    target = HERE / "candidates/early-tall-pipe-clearance.fm2"
    target.parent.mkdir(exist_ok=True)
    shutil.copyfile(tape, target)
    return dict(label=label, movie=target.relative_to(HERE).as_posix(), movie_sha256=carry.digest(tape),
                trace_sha256=digest, matching_samples=len(samples[label]),
                samples=[contact.point(f, pin[f]) for f in (7097, 7098, 7109, 7146, 7148, 7152, 7154)],
                source_plant=source_plant(pin[7152]))


def main():
    pinned, unbraked, trace_sha = contact.controls()
    original = donor()
    clearances, first = clearance(pinned, unbraked)
    samples, receipt, roots, second = replay(clearances, pinned, unbraked)
    proof = pin_witness(samples, receipt)
    del receipt["candidates"]
    report = dict(parent_movie_sha256=carry.digest(MOVIE), parent_trace_sha256=trace_sha, donor=original,
                  clearance=first, descent=dict(receipt=receipt, **second), pinned=proof)
    (OUT / "native-report.json").write_text(json.dumps(report, indent=2) + "\n")
    report["ordered"] = screen(roots, unbraked)
    evidence = json.dumps(report, indent=2) + "\n"
    (OUT / "report.json").write_text(evidence)
    sys.stdout.write(evidence)


if __name__ == "__main__":
    main()
