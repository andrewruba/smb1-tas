#!/usr/bin/env python3
"""Vary Mario's tall-pipe launch phase with small NES controller changes."""

from collections import Counter
import importlib.util
from itertools import combinations, product
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = ROOT / "local/experiments/E455"
PARENT = HERE.parent / "E450-four-two-plant-free-source-camera-hold/contact.py"
spec = importlib.util.spec_from_file_location("contact", PARENT)
contact = importlib.util.module_from_spec(spec)
spec.loader.exec_module(contact)
carry, recovery = contact.carry, contact.recovery
carry.OUT = OUT
MOVIE = contact.MOVIE
BRANCH, CLEAR, ROOT_FRAME, GATE, END = 7099, 7112, 7146, 7160, 7163
EDITS = ("R.......", ".L......", "........", carry.BRAKE, carry.BOTH, carry.NEUTRAL)
WITNESS = "7101-left-7100-7101-7108-a24"


def approach_cases():
    for launch, last in ((7101, 7109), (7102, 7111)):
        sequences = tuple(product(range(BRANCH + 1, last + 1), EDITS))
        yield str(launch), launch, ()
        for frame, mask in sequences:
            yield f"{launch}-{frame}-{EDITS.index(mask)}", launch, ((frame, frame, mask),)
        if launch == 7101:
            for (first, first_mask), (second, second_mask) in combinations(sequences, 2):
                if first == second:
                    continue
                label = f"{launch}-{first}-{EDITS.index(first_mask)}-{second}-{EDITS.index(second_mask)}"
                yield label, launch, ((first, first, first_mask), (second, second, second_mask))


def marginal_cases():
    for launch, end, amount in ((7101, 7109, 3), (7101, 7109, 4), (7102, 7110, 3),
                                (7102, 7110, 4), (7101, 7109, 5)):
        for dates in combinations(range(BRANCH + 1, end + 1), amount):
            if launch == 7102 and dates[-1] - dates[0] > 5:
                continue
            yield f"{launch}-left-" + "-".join(map(str, dates)), launch, tuple(
                (frame, frame, carry.BRAKE) for frame in dates
            )


def run(name, end, configs, capture, pinned, budget):
    job = carry.job_for(MOVIE, BRANCH, end, configs, capture)
    assert job["limits"]["max_emulated_frames"] <= budget
    samples, receipt = carry.batch(name, MOVIE, job, True)
    assert samples.pop("baseline") == {
        f: pinned[f] for start, stop in capture for f in range(start, stop + 1)
    }
    return samples, receipt


def normal(ram):
    return carry.live(ram) and ram[0x750:0x752] == bytes((47, 0))


def select_clearances(pinned, unbraked):
    def trials_for(configs):
        return tuple((name, carry.route(BRANCH, CLEAR, ((launch, CLEAR - launch + 1),), edits))
                     for name, (launch, edits) in configs.items())

    configs = {name: (launch, edits) for name, launch, edits in approach_cases()}
    trials = trials_for(configs)
    assert len(trials) <= 2_100
    samples, receipts = {}, []
    for offset in range(0, len(trials), 1000):
        trace, receipt = run(f"tall-clearance-{offset // 1000 + 1:03}", CLEAR,
                             trials[offset:offset+1000], ((BRANCH, CLEAR),), pinned, 21_000)
        samples.update(trace)
        del receipt["candidates"]
        receipts.append(receipt)
    assert sum(row["advances"] for row in receipts) <= 40_000
    assert all(samples[name][7109][0x785] == 16 for name in ("7101", "7102"))
    extra = {name: (launch, edits) for name, launch, edits in marginal_cases()}
    assert len(extra) <= 900
    extra_samples, extra_receipt = run("tall-clearance-margin-001", CLEAR, trials_for(extra),
                                      ((BRANCH, CLEAR),), pinned, 19_000)
    configs.update(extra)
    samples.update(extra_samples)
    del extra_receipt["candidates"]
    receipts.append(extra_receipt)
    unbraked_x = carry.x16(unbraked[CLEAR])
    selected = []
    unique = {7101: {}, 7102: {}}
    for label, trace in samples.items():
        launch, edits = configs[label]
        ram = trace[CLEAR]
        if carry.x16(ram) < unbraked_x - 64 or not all(normal(b) and b[0x785] == 0 for b in trace.values()):
            continue
        assert trace[launch][0x1D] == 1 and carry.signed(trace[launch][0x9F]) < 0
        key = carry.x16(ram), ram[0x57], ram[0x705]
        point = dict(label=label, launch=launch, edits=edits, loss_ticks=unbraked_x - key[0],
                     obstacle=contact.point(7109, trace[7109]), clear=contact.point(CLEAR, ram),
                     force=ram[0x705])
        unique[launch].setdefault(key, point)
    for tuples in unique.values():
        selected.extend(tuples[state] for state in sorted(tuples, reverse=True)[:6])
    return selected, dict(receipts=receipts, distinct_by_launch={k: len(v) for k, v in unique.items()})


def descent_replays(clearances, pinned, unbraked):
    cases = {}
    for row in clearances:
        for hold in range(9, 39):
            cases[f"{row['label']}-a{hold}"] = row["launch"], hold, row["edits"]
    for hold in range(25, 45):
        cases[f"7100-a{hold}"] = 7100, hold, ()
    trials = tuple((label, carry.route(BRANCH, END, ((launch, hold),), edits))
                   for label, (launch, hold, edits) in cases.items())
    assert len(trials) <= 380
    capture = ((BRANCH, BRANCH), (ROOT_FRAME - 1, END))
    batch = "descent-phases-margin-001" if clearances else "descent-phases-001"
    samples, receipt = run(batch, END, trials, capture, pinned, 35_000)
    witness = pin_witness(samples, receipt, clearances) if WITNESS in samples else None
    del receipt["candidates"]
    stops = Counter()
    safe, gap132, useful = None, None, []
    latest_hold = None
    candidates = {}
    for label, trace in samples.items():
        stop = next((f for f, ram in trace.items() if f >= ROOT_FRAME and normal(ram) and ram[0x785] == 16), None)
        if stop is not None:
            stops[stop] += 1
            row = contact.point(stop, trace[stop]) | {"label": label}
            if latest_hold is None or (row["frame"], row["x16"]) > (latest_hold["frame"], latest_hold["x16"]):
                latest_hold = row
        for frame, ram in trace.items():
            if not ROOT_FRAME <= frame <= GATE or not normal(ram) or carry.camera(ram) > contact.CAMERA:
                continue
            row = contact.point(frame, ram) | {"label": label, "player_state": ram[0x1D]}
            if row["y"] == 128 and row["player_state"] == 0:
                if safe is None or (row["x16"], -frame) > (safe["x16"], -safe["frame"]):
                    safe = row
            if row["separation"] >= 132:
                if gap132 is None or (row["x16"], -frame) > (gap132["x16"], -gap132["frame"]):
                    gap132 = row
                if row["x16"] + contact.foot_reach(max(0, row["speed"]), GATE - frame) >= contact.MOUTH:
                    useful.append(row)
        ram = trace[ROOT_FRAME]
        if normal(ram) and ram[0x785] == 0 and carry.x16(ram) >= carry.x16(unbraked[ROOT_FRAME]) - 32:
            state = recovery.state(ram)
            prev = trace[ROOT_FRAME - 1]
            if carry.x16(prev) // 16 - carry.camera(prev) == 131 and state[-1][1] >= 0:
                candidates.setdefault(state, (label, trace))
    results = dict(receipt=receipt, first_source_stops=dict(sorted(stops.items())),
                   latest_source_stop=latest_hold, farthest_camera_safe_support=safe,
                   farthest_gap132=gap132, potentially_useful_gap132=useful,
                   distinct_on_pace_descents=len(candidates), fceux_witness=witness)
    return results, candidates


def pin_witness(samples, receipt, clearances):
    tape = OUT / receipt["batch"] / "candidates" / f"{WITNESS}.fm2"
    movie_sha = carry.digest(tape)
    assert movie_sha == receipt["candidates"][tape.name]
    folder = OUT / "fceux-five-sixteenth-clearance"
    if not folder.exists():
        verify = HERE.parent / "E105-eight-four-nearer-fish/verify.py"
        subprocess.run([sys.executable, "-B", str(verify), "--movie", str(tape), "--out", str(folder),
                        "--start", str(BRANCH), "--end", str(END)], cwd=ROOT, check=True,
                       stdout=sys.stderr, env=dict(os.environ, QT_QPA_PLATFORM="minimal", SDL_VIDEODRIVER="dummy"))
    pinned, trace_sha = carry.pin_samples(tape, folder)
    assert all(pinned[frame] == ram for frame, ram in samples[WITNESS].items())
    clearance = next(row for row in clearances if WITNESS.startswith(row["label"] + "-a"))
    for key in ("obstacle", "clear"):
        frame = clearance[key]["frame"]
        assert contact.point(frame, pinned[frame]) == clearance[key]
    assert (carry.x16(pinned[7109]), pinned[7109][0x785]) == (19759, 0)
    assert (carry.x16(pinned[7110]), pinned[7110][0xCE]) == (19799, 69)
    selected = HERE / "candidates/late-tall-pipe-clearance.fm2"
    selected.parent.mkdir(exist_ok=True)
    shutil.copyfile(tape, selected)
    return dict(movie=selected.relative_to(HERE).as_posix(), movie_sha256=movie_sha,
                trace_sha256=trace_sha, compared_samples=len(samples[WITNESS]),
                checkpoints=[contact.point(f, pinned[f]) for f in (7099, 7109, 7110, 7112, 7146, 7152, 7154)])


def ordered_models(candidates, unbraked):
    collision = recovery.collision_model(recovery.terrain(unbraked[ROOT_FRAME]))
    by_height = {}
    ordered = sorted(candidates, key=lambda row: (-row[0], -row[2], row[-1]))
    for state in ordered:
        label, trace = candidates[state]
        ram = trace[ROOT_FRAME]
        assert recovery.terrain(ram) == recovery.terrain(unbraked[ROOT_FRAME])
        assert all(not trace[f][0x3a1] and not trace[f][0x723]
                   and recovery.terrain(trace[f]) == recovery.terrain(ram)
                   for f in range(ROOT_FRAME, GATE + 1))
        assert all(recovery.check_pair(trace[f - 1], trace[f], collision) is not None
                   for f in range(ROOT_FRAME + 1, GATE + 1))
        by_height.setdefault((int(label.split("-")[0]), *state[-1][:3]), (state, label))
    recovery.FIRST = ROOT_FRAME
    recovery.MAX_ADVANCES = 6_000_000
    recovery.future_reach = contact.foot_reach
    material = sorted(by_height.values(), key=lambda pair: (pair[0][-1][0], -pair[0][0], pair[1]))
    # Prefer the new later launch, then sample the full range of top-contact
    # heights. Each model still uses that exact observed horizontal state.
    later = [(state, label) for state, label in material if not label.startswith("7100-")]
    primary = later or material
    indices = sorted(set(i * (len(primary) - 1) // 5 for i in range(6))) if primary else []
    return [dict(label=label, root=state, model=recovery.screen({state: label}, collision))
            for state, label in (primary[i] for i in indices)]


def main():
    pinned, unbraked, source_trace_sha = contact.controls()
    clearances, first = select_clearances(pinned, unbraked)
    second, candidates = descent_replays(clearances, pinned, unbraked)
    report = dict(parent_movie_sha256=carry.digest(MOVIE), parent_trace_sha256=source_trace_sha,
                  clearance=first, selected=clearances, descent=second)
    (OUT / "native-report.json").write_text(json.dumps(report, indent=2) + "\n")
    report["ordered"] = ordered_models(candidates, unbraked)
    evidence = json.dumps(report, indent=2) + "\n"
    (OUT / "report.json").write_text(evidence)
    sys.stdout.write(evidence)


if __name__ == "__main__":
    main()
