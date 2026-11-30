#!/usr/bin/env python3
"""Compare capped fall phases and the right-pipe restart in NES 4-2."""

import argparse
from collections import defaultdict
import importlib.util
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
EXPERIMENTS = HERE.parent
LOCAL = ROOT / "local/experiments"
OUT = LOCAL / "E442"
E434 = EXPERIMENTS / "E434-four-two-west-return-subpixels"
E131 = EXPERIMENTS / "E131-four-two-interleaved-roof-turn"
spec = importlib.util.spec_from_file_location("e434_replay", E434 / "trim.py")
trim = importlib.util.module_from_spec(spec)
spec.loader.exec_module(trim)
trim.OUT = trim.floor.OUT = trim.stairs.OUT = OUT
sys.path.insert(0, str(EXPERIMENTS / "E121-four-two-opening-acceleration"))
from opening import RAW_MASKS, advance, input_class, position, ram_state  # noqa: E402


EARLY = E131 / "candidates/earlier-clean-drop.fm2"
EARLY_ARCHIVE = LOCAL / "E131/fceux-early-001"
EARLY_OUT = OUT / "fceux-e131-control-001"
WINDOWS = {"e122": (7653, 7659), "e311": (7653, 7659), "e131": (7654, 7657)}
LAST, LAST_LAUNCH = 7670, 7666
LEFT, A, CAP = 2, 128, 40
MAX_ADVANCES, MAX_WIDTH = 1_500_000, 80_000


def masks(launch, ground):
    options = {}
    for raw in RAW_MASKS if ground else range(4):
        cls = input_class(raw, ground, ground and not launch)
        options.setdefault(cls, raw | (A if launch else 0))
    return [(raw, cls) for cls, raw in options.items()]


GROUND, LAUNCH, AIR = masks(False, True), masks(True, True), masks(False, False)


def pinned_replay(movie, folder, first, end):
    if not (folder / "validation.json").is_file():
        subprocess.run([sys.executable, "-B", str(trim.floor.VERIFY), "--movie", str(movie),
                        "--out", str(folder), "--start", str(first), "--end", str(end)], cwd=ROOT,
                       env=dict(os.environ, QT_QPA_PLATFORM="minimal", SDL_VIDEODRIVER="dummy"),
                       check=True, stdout=sys.stderr)
    return trim.stairs.pinned(folder, movie, first, end)


def archives(include_early=False):
    rows, hashes = {}, {}
    for key in ("e122", "e311"):
        rows[key], hashes[key] = trim.control(key, WINDOWS[key][0])
    first, landed = WINDOWS["e131"]
    early, sha = trim.stairs.pinned(EARLY_ARCHIVE, EARLY, first, 7660)
    recorded = json.loads((E131 / "evidence.json").read_text())
    assert sha == recorded["replays"]["early"]["trace_sha256"]
    assert trim.floor.digest(EARLY) == recorded["replays"]["early"]["hashes"]["movie"]
    if include_early:
        checked, verified = pinned_replay(EARLY, EARLY_OUT, first, trim.END)
        assert all(checked[f] == data for f, data in early.items())
        early = checked
        hashes["e131_control_replay"] = verified
    rows["e131"], hashes["e131"] = early, sha
    assert position(early[landed]) == 15105 and ram_state(early[landed])[0] == -24
    return rows, hashes


def advance_from(before, raw, fresh):
    ground = before[0x1D] == 0
    return advance(ram_state(before), input_class(raw, ground, ground and not fresh))


def check_archive(rows, start, end):
    checks = 0
    for f in range(start + 1, end + 1):
        before, after = rows[f - 1], rows[f]
        raw = after[0x6FC]
        fresh = before[0x1D] == 0 and after[0x1D] == 1
        expected = advance_from(before, raw, fresh)
        assert all(data[0x0E] == 8 and data[0x490] == 255 and data[0x6D6] == 6
                   for data in (before, after)), f
        assert ram_state(after) == expected and position(after) == position(before) + expected[0], f
        checks += 1
    return checks


def landing_phases(rows, movie, start, landed):
    assert rows[landed][0x1D] == 0 and rows[landed][0xCE] == 128
    assert all(rows[f][0x1D] == 2 and ram_state(rows[f])[0] == -24 for f in range(start, landed))
    original = trim.stairs.movie_pads(movie)
    phases = {}
    for count in range(landed - start + 1):
        motion, x = ram_state(rows[start]), position(rows[start])
        inputs = {}
        for f in range(start + 1, landed + 1):
            old = trim.decode(original[f - 1])
            raw = old & ~LEFT | (LEFT if f > landed - count else 0)
            assert raw & 1 == 0
            motion = advance(motion, input_class(raw, False, False))
            x += motion[0]
            assert x == position(rows[f]) and motion[0] == -24
            if raw != old:
                inputs[f] = raw
        assert motion[:1] + motion[2:] == ram_state(rows[landed])[:1] + ram_state(rows[landed])[2:]
        phases[motion] = (x, inputs)
    assert len(phases) == landed - start + 1
    return phases


def west_allowance(raw, steps):
    return sum(max(-CAP, raw - 2 * age) for age in range(1, steps + 1))


def model(phases, landed, target):
    frontier = {(motion, 0): (x, motion[1], [], edits) for motion, (x, edits) in phases.items()}
    layers, checked, pruned = [], 0, 0
    for f in range(landed + 1, LAST + 1):
        next_layer = {}
        for (motion, launched), (x, force, tape, preparation) in frontier.items():
            if launched:
                motions = ((launched, AIR),)
            elif f < LAST_LAUNCH:
                motions = ((0, GROUND), (f, LAUNCH))
            elif f == LAST_LAUNCH:
                motions = ((f, LAUNCH),)
            else:
                raise AssertionError((f, motion))
            for jump, options in motions:
                for raw, cls in options:
                    checked += 1
                    advanced = advance(motion, cls)
                    x_next = x + advanced[0]
                    if x_next + west_allowance(advanced[0], LAST - f) > target:
                        pruned += 1
                        continue
                    key = (advanced, jump)
                    old = next_layer.get(key)
                    if old is None or x_next < old[0]:
                        next_layer[key] = (x_next, force, tape + [raw], preparation)
        assert len(next_layer) <= MAX_WIDTH and checked <= MAX_ADVANCES, (f, len(next_layer), checked)
        frontier = next_layer
        layers.append(dict(frame=f, width=len(frontier),
                           westmost_x16=min((value[0] for value in frontier.values()), default=None)))
    leaders = {}
    for (motion, launched), (x, force, tape, preparation) in sorted(frontier.items(), key=lambda item: item[1][0]):
        if motion[0] == -CAP:
            leaders.setdefault(launched, dict(x16=x, force=force, launch=launched, motion=motion,
                                              tape=tape, coast_edits=preparation))
    return dict(transitions=checked, pruned=pruned, layers=layers, leaders=list(leaders.values()),
                best_cap_x16=min((row["x16"] for row in leaders.values()), default=None))


def model_all(rows):
    movies = trim.MOVIES | {"e131": EARLY}
    target = position(rows["e122"][LAST]) + 32
    evidence, checks = {}, {}
    for label, (first, landed) in WINDOWS.items():
        checks[label] = check_archive(rows[label], first, 7660 if label == "e131" else LAST)
        phases = landing_phases(rows[label], movies[label], first, landed)
        phase_ids = sorted(key[1] for key in phases)
        evidence[label] = dict(model(phases, landed, target), landing_forces=phase_ids)
    stock = rows["e122"][WINDOWS["e122"][1]]
    motion, x = ram_state(stock), position(stock)
    grant = {(motion[0], force, *motion[2:]): (x, {}) for force in range(0, 256, 4)}
    evidence["granted_7659"] = dict(model(grant, WINDOWS["e122"][1], target),
                                     landing_forces=list(range(0, 256, 4)))
    return evidence, checks


def edits_for(label, plan, first_hold, last_shift):
    _, landed = WINDOWS[label]
    movie = trim.MOVIES[label]
    stock = trim.stairs.movie_pads(movie)
    result = {int(f): raw for f, raw in plan["coast_edits"].items()}
    for f, raw in enumerate(plan["tape"], landed + 1):
        if plan["launch"] <= f < plan["launch"] + first_hold:
            raw |= A
        result[f] = raw
    final = 7689 if label == "e311" else 7688
    length = 2 if label == "e311" else 3
    if last_shift:
        moved = final + last_shift
        for f in range(min(final, moved), max(final, moved) + length):
            old = trim.decode(stock[f - 1])
            result[f] = (old & ~A) | (A if moved <= f < moved + length else 0)
    return {f: raw for f, raw in result.items() if raw != trim.decode(stock[f - 1])}


def case_sets(model_reports):
    cases = defaultdict(dict)
    leaders = sorted((dict(plan, parent=label) for label in ("e122", "e311")
                      for plan in model_reports[label]["leaders"]), key=lambda item: item["x16"])[:6]
    if model_reports["e131"]["leaders"]:
        leaders.append(dict(model_reports["e131"]["leaders"][0], parent="e131"))
    seen = defaultdict(set)
    for index, plan in enumerate(leaders):
        label = plan["parent"]
        for first_hold in (1, 3):
            for last_shift in (0, -1, 1):
                edits = edits_for(label, plan, first_hold, last_shift)
                key = tuple(sorted(edits.items()))
                if edits and key not in seen[label]:
                    seen[label].add(key)
                    case = f"{label}-plan-{index + 1:02}-a{first_hold}-final{last_shift + 1}"
                    cases[label][case] = edits
    return dict(cases)


def run_batches(rows, reports):
    trim.MOVIES["e131"] = EARLY
    all_cases = case_sets(reports)
    assert sum(map(len, all_cases.values())) <= 42
    batches, traces, reports = {}, {}, []
    for label, (first, _) in WINDOWS.items():
        cases = all_cases.get(label, {})
        if not cases:
            if label == "e131":
                continue
            cases = {f"{label}-explicit-control": {}}
        name = f"restart-{label}"
        traces[name], batches[label] = trim.replay(name, label, first, cases, 12_000, rows[label])
        for row in trim.compare(name, cases, traces[name], rows[label]):
            episode = traces[name][row["case"]]
            row["parent"] = label
            row["absolute_x16"] = position(episode[trim.CHECK])
            row["ascent_gain"] = max((dict(frame=f, x16=position(episode[f]),
                                             gain_x16=position(rows[label][f]) - position(episode[f]))
                                          for f in range(WINDOWS[label][1], LAST + 1)),
                                         key=lambda sample: sample["gain_x16"])
            reports.append(row)
    assert sum(item["counters"]["emulated_frames"] for item in batches.values()) <= 36_000
    reports.sort(key=lambda row: row["absolute_x16"])
    return batches, traces, reports


def selected_outcomes(rows, traces):
    stock = position(rows["e122"][trim.CHECK])
    leaders = [row for row in traces if row["ranked"]]
    winners = [row for row in leaders if row["absolute_x16"] < stock]
    timing_gates = [row for row in traces if row["early_mouth"]]
    by_parent = {}
    for label in WINDOWS:
        matches = [row for row in traces if row["parent"] == label]
        if matches:
            peak = max(matches, key=lambda row: row["ascent_gain"]["gain_x16"])
            by_parent[label] = dict(attempts=len(matches), valid=sum(row["ranked"] for row in matches),
                                    best=matches[0], peak_ascent=peak["ascent_gain"])
    return dict(attempts=len(traces), playable_latches=len(leaders), improvements=len(winners),
                qualifying_early=[row["case"] for row in timing_gates], best_valid=leaders[:2],
                by_parent=by_parent)


def pin_winners(rows, traces, observed):
    stock = position(rows["e122"][trim.CHECK])
    outcomes = []
    for candidate in [row for row in observed if row["ranked"] and row["absolute_x16"] < stock][:2]:
        name = candidate["case"]
        generated = trim.floor.movie_for(candidate["batch"], name)
        destination = HERE / "candidates" / f"{name}.fm2"
        destination.parent.mkdir(exist_ok=True)
        shutil.copyfile(generated, destination)
        first = WINDOWS[candidate["parent"]][0]
        pinned, sha = pinned_replay(destination, OUT / f"fceux-{name}", first, trim.PIN_END)
        native = traces[candidate["batch"]][name]
        assert all(pinned[frame] == ram for frame, ram in native.items())
        playable = next(f for f, ram in pinned.items() if trim.world_eight(ram)
                        and (ram[0x770], ram[0x772], ram[0x0E], ram[0x74E]) == (1, 3, 8, 1))
        outcomes.append(dict(name=name, trace_sha256=sha, movie_sha256=trim.floor.digest(destination),
                             playable_eight_one=playable, matched_samples=len(native)))
    return outcomes


def early_carry(rows, reports, observed):
    label = "e131"
    if not reports[label]["leaders"]:
        return None
    movie = trim.MOVIES[label]
    original = trim.stairs.movie_pads(movie)
    plan = reports[label]["leaders"][0]
    cases = {}
    for hold in (1, 3):
        for shift in (0, -1, 1):
            initial = edits_for(label, plan, hold, shift)
            for down in (7711, 7712):
                edits = initial.copy()
                for f in range(LAST + 1, down + 1):
                    raw = edits.get(f, trim.decode(original[f - 1]))
                    edits[f] = 4 if f == down else 66 | (raw & A)
                cases[f"earlier-a{hold}-final{shift+1}-down{down}"] = {
                    f: raw for f, raw in edits.items() if raw != trim.decode(original[f - 1])
                }
    first = WINDOWS[label][0]
    native, receipt = trim.replay("early-carry", label, first, cases, 9_000, rows[label])
    results = []
    prior = min(row["absolute_x16"] for row in observed if row["parent"] == label)
    for key, episode in native.items():
        cap = next((f for f, ram in episode.items() if ram_state(ram)[0] == -CAP), None)
        settled = next((f for f, ram in episode.items() if f > cap and ram[0x1D] == 0), None)
        x = position(episode[trim.CHECK])
        latch = next((f for f in range(trim.CHECK, trim.END + 1) if episode[f - 1][0x0E] == 8
                      and episode[f][0x0E] == 3 and trim.world_eight(episode[f])), None)
        results.append(dict(case=key, x16_7710=x, gain_x16=prior-x, gap_x16=x-trim.MOUTH,
                            first_cap=cap, second_support=settled, latch=latch,
                            matched_cap_projection_x16=position(episode[LAST]) - CAP * (trim.CHECK - LAST),
                            samples={str(f): trim.sample(f, episode[f])
                                     for f in (7657, 7667, LAST, settled, 7710, 7711, 7712)}))
    valid = sorted((row for row in results if row["latch"]), key=lambda row: (row["latch"], row["x16_7710"]))
    leader = valid[0] if valid else None
    if leader is not None and leader["gain_x16"] > 0:
        key = leader["case"]
        destination = HERE / "candidates" / "early-right-pipe-return.fm2"
        destination.parent.mkdir(exist_ok=True)
        generated = trim.floor.movie_for("early-carry", key)
        if not destination.exists():
            shutil.copyfile(generated, destination)
        assert trim.floor.digest(generated) == trim.floor.digest(destination)
        assert trim.changed_rows(movie, destination) == sorted(cases[key])
        pinned, trace_sha = pinned_replay(destination, OUT / "fceux-early-carry-001", first, trim.PIN_END)
        assert all(pinned[f] == ram for f, ram in native[key].items())
        playable = next(f for f, ram in pinned.items() if trim.world_eight(ram)
                        and (ram[0x770], ram[0x772], ram[0x0E], ram[0x74E]) == (1, 3, 8, 1))
        leader.update(movie_sha256=trim.floor.digest(destination), trace_sha256=trace_sha,
                      playable_eight_one=playable, matched_samples=len(native[key]), edits=cases[key])
    return dict(receipt=receipt, prior_best_x16=prior, attempts=len(cases), correct_latches=len(valid),
                best_valid=leader, best_x16=min(row["x16_7710"] for row in results))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("model", "report"))
    args = parser.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    rows, hashes = archives(include_early=args.stage == "report")
    reports, checks = model_all(rows)
    outcome = dict(archives=hashes, model_checks=checks, model=reports,
                   source_sha256=trim.floor.digest(ROOT / "external/smb1-disassembly/src/prg.asm"),
                   stock_x16_on_7670=position(rows["e122"][LAST]))
    if args.stage == "report":
        batches, traces, observed = run_batches(rows, reports)
        trim.floor.report(OUT / "all-results.json", observed)
        outcome.update(batches=batches, observed=selected_outcomes(rows, observed),
                       pins=pin_winners(rows, traces, observed),
                       early_carry=early_carry(rows, reports, observed))
    print(json.dumps(outcome, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
