#!/usr/bin/env python3
"""Measure fine controller changes on two timed 4-2 roof returns."""

import argparse
from collections import defaultdict
import importlib.util
import json
import os
from pathlib import Path
import subprocess
import sys


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
LOCAL = ROOT / "local/experiments"
OUT = LOCAL / "E434"
HELPER = HERE.parent / "E400-four-two-west-pipe-lip-jump/floor.py"
spec = importlib.util.spec_from_file_location("west_return_replay", HELPER)
floor = importlib.util.module_from_spec(spec)
spec.loader.exec_module(floor)
stairs = floor.stairs
floor.OUT = stairs.OUT = OUT
E122 = HERE.parent / "E122-four-two-facing-clip-exit"
E131 = HERE.parent / "E131-four-two-interleaved-roof-turn"
MOVIES = {"e122": E122 / "candidates/world-eight-7711.fm2", "e311": floor.SOURCE}
PINS = {"e122": LOCAL / "E122/fceux-retimed-roof-001", "e311": floor.PILOT}
LAND, CHECK, LATCH, END, PIN_END = 7659, 7710, 7711, 7712, 7940
SAMPLES = (LAND, 7660, 7669, 7688, CHECK, LATCH)
MOUTH = 812 * 16 + 15
R, L, B, A = 1, 2, 64, 128
MOTION_BITS = R | L | B


def decode(bitmap):
    return sum(value for value, char in zip((1, 2, 4, 8, 16, 32, 64, 128), bitmap) if char != ".")


def sample(date, ram):
    return dict(floor.describe(date, ram), camera=ram[0x71A] * 256 + ram[0x71C],
                warp=ram[0x6D6], engine=ram[0x0E], world=ram[0x75F] + 1, level=ram[0x75C] + 1,
                pointer=ram[0x750], entrance=ram[0x751], interval=ram[0x77F])


def world_eight(ram):
    return (ram[0x75F], ram[0x75C], ram[0x750], ram[0x751]) == (7, 0, 48, 0)


def control(name, first=7599):
    rows, trace_sha = stairs.pinned(PINS[name], MOVIES[name], first, PIN_END)
    if name == "e122":
        evidence = floor.load(E122 / "evidence.json")["world_eight_replay"]
        assert trace_sha == evidence["trace_sha256"] and floor.digest(MOVIES[name]) == evidence["hashes"]["movie"]
    else:
        evidence = floor.load(floor.E311 / "evidence.json")
        assert trace_sha == evidence["transferred_trace_sha256"] and floor.digest(MOVIES[name]) == evidence["transferred_sha256"]
    assert stairs.pose(rows[LAND]).x == 937 * 16 + 12 and rows[LAND][0x1D] == 0
    assert (rows[LAND][0x57], rows[LAND][0x705], rows[LAND][0x33]) == (232, 0 if name == "e122" else 52, 3)
    assert (stairs.pose(rows[CHECK]).x, rows[CHECK][0x57]) == (13043 if name == "e122" else 13045, 216)
    assert rows[LATCH][0x0E] == 3 and world_eight(rows[LATCH])
    return rows, trace_sha


def replay(label, name, first, cases, budget, parent):
    movie = MOVIES[name]
    original = stairs.movie_pads(movie)
    trials = [stairs.edited_trial(identifier, edits, original) for identifier, edits in cases.items()]
    goal = dict(id="world-eight-pipe", kind="diagnostic", start_frame=CHECK, end_frame=END,
                when={"0x000e": 3, "0x075f": 7, "0x0750": 48, "0x0751": 0}, previous={"0x000e": 8})
    config = dict(schema_version=2, branch_frame=first, end_frame=END, trials=trials, milestones=[goal],
                  references={}, continuations=[], trace_windows=[dict(start_frame=first, end_frame=END)],
                  limits=dict(max_episodes=len(trials) + 1, max_emulated_frames=budget))
    stairs.validate_config(config, stairs.h.read_movie(movie)[3])
    directory, config_path = OUT / f"{label}-001", OUT / f"{label}.json"
    if not directory.exists():
        floor.report(config_path, config)
        subprocess.run([sys.executable, "-B", str(ROOT / "scripts/try_inputs_v2.py"), "--movie", str(movie),
                        "--config", str(config_path), "--out", str(directory), "--timeout", "180"],
                       check=True, cwd=ROOT, stdout=sys.stderr)
    receipt = floor.load(directory / "run.json")
    counters, hashes = receipt["counters"], receipt["hashes_sha256"]
    trace = directory / "trace.csv"
    settings = floor.load(ROOT / "toolchain.json")
    assert receipt["status"] == "complete" and receipt["config"] == config
    assert counters["control_replays"] == 1 and counters["episodes"] == len(cases) + 1
    assert counters["emulated_frames"] <= budget
    assert hashes["movie"] == floor.digest(movie) and hashes["config"] == floor.digest(config_path)
    assert hashes["rom"] == settings["baseline"]["rom_file_sha256"]
    assert hashes["runner"] == floor.digest(ROOT / settings["nesl"]["executable_path"])
    assert receipt["outputs_sha256"][trace.name] == floor.digest(trace)
    grouped = defaultdict(dict)
    for row in stairs.rows(trace):
        grouped[row["episode_id"]][int(row["frame"])] = bytes.fromhex(row["ram_hex"])
    assert grouped.pop("baseline") == {f: parent[f] for f in range(first, END + 1)}
    assert set(grouped) == set(cases)
    assert all(list(rows) == list(range(first, END + 1)) and rows[first] == parent[first] for rows in grouped.values())
    return grouped, dict(counters=counters, trace_sha256=receipt["outputs_sha256"][trace.name],
                         config_sha256=hashes["config"])


def compare(label, cases, traces, parent):
    reports = []
    for case, edits in cases.items():
        rows = traces[case]
        samples = {date: sample(date, rows[date]) for date in SAMPLES}
        gains = {date: stairs.pose(parent[date]).x - stairs.pose(rows[date]).x for date in SAMPLES}
        latch = next((f for f in range(CHECK, END + 1) if rows[f - 1][0x0E] == 8
                      and rows[f][0x0E] == 3 and world_eight(rows[f])), None)
        end_pose = samples[CHECK]
        valid = (latch is not None and latch <= LATCH and end_pose["camera"] == 770 and end_pose["warp"] == 6
                 and end_pose["engine"] in (3, 8) and end_pose["raw"] == -40)
        ready = (end_pose["camera"] == 770 and end_pose["warp"] == 6 and end_pose["engine"] == 8
                 and end_pose["raw"] == -40 and stairs.pose(rows[CHECK]).x <= MOUTH)
        reports.append(dict(batch=label, case=case, edits=edits, west_gain_sixteenths=gains,
                            samples=samples, actual_latch=latch, ranked=valid, early_mouth=ready))
    return reports


def one_row():
    base = stairs.movie_pads(MOVIES["e122"])
    cases = {}
    for date in range(7621, 7670):
        original = decode(base[date - 1])
        for bits in (0, R, L, R | L, B, R | B, L | B, R | L | B):
            changed = (original & ~MOTION_BITS) | bits
            if changed != original:
                cases[f"f{date}-p{changed:03}"] = {date: changed}
    return cases


def follow_cases(singles):
    viable = [item for item in singles if item["ranked"]]
    early = sorted([row for row in viable if max(row["edits"]) <= LAND and row["west_gain_sixteenths"][LAND] > 0],
                   key=lambda row: row["west_gain_sixteenths"][LAND], reverse=True)[:4]
    late = sorted([row for row in viable if min(row["edits"]) > LAND and row["west_gain_sixteenths"][7669] > 0],
                  key=lambda row: row["west_gain_sixteenths"][7669], reverse=True)[:6]
    if early and late:
        return {f"pair-{index + 1}": left["edits"] | right["edits"]
                for index, (left, right) in enumerate((left, right) for left in early for right in late)}
    cases = {}
    for turn in range(7661, 7664):
        for turn_bits in (R, R | L):
            for hold in (1, 2, 3):
                end = turn + hold
                pads = {date: L | B for date in range(7660, max(7665, end + 1))}
                pads[turn] = turn_bits
                pads.update({date: L | A for date in range(turn + 1, end + 1)})
                cases[f"turn-{turn}-p{turn_bits}-a{hold}"] = pads
    archived_movie = E131 / "candidates/first-ranked-drop.fm2"
    old, _ = stairs.pinned(LOCAL / "E131/fceux-drop-001", archived_movie, LAND, LAND)
    assert (stairs.pose(old[LAND]).x, old[LAND][0x705], old[LAND][0x57]) == (15004, 32, 232)
    base, donor = map(stairs.movie_pads, (MOVIES["e122"], archived_movie))
    assert base[LAND:] == donor[LAND:]
    edits = {date: decode(changed) for date, (current, changed) in enumerate(zip(base, donor), 1) if current != changed}
    assert all(7599 < f <= LAND for f in edits)
    cases["e131-first-ranked"] = edits
    return cases


def changed_rows(source, movie):
    baseline, candidate = [path.read_text().splitlines() for path in (source, movie)]
    assert len(baseline) == len(candidate)
    result, date = [], 0
    for start, end in zip(baseline, candidate):
        if not start.startswith("|"):
            assert start == end
            continue
        date += 1
        old, new = start.split("|"), end.split("|")
        assert old[:2] == new[:2] and old[3:] == new[3:]
        if old[2] != new[2]:
            result.append(date)
    return result


def pin(name, witness, traces):
    movie = floor.movie_for(witness["batch"], witness["case"])
    native = traces[witness["batch"]][witness["case"]]
    first = min(native)
    label = f"fceux-{name}-001"
    if not (OUT / label).exists():
        subprocess.run([sys.executable, "-B", str(floor.VERIFY), "--movie", str(movie),
                        "--out", str(OUT / label), "--start", str(first), "--end", str(PIN_END)],
                       env=dict(os.environ, QT_QPA_PLATFORM="minimal", SDL_VIDEODRIVER="dummy"),
                       cwd=ROOT, stdout=sys.stderr, check=False)
    pinned, proof = floor.pin(movie, label, first, PIN_END)
    assert all(pinned[f] == ram for f, ram in native.items())
    playable = next((f for f, ram in pinned.items() if world_eight(ram)
                     and (ram[0x770], ram[0x772], ram[0x0E], ram[0x74E]) == (1, 3, 8, 1)), None)
    changed = changed_rows(MOVIES[name], movie)
    assert all(date in witness["edits"] for date in changed)
    return dict(witness, movie_sha256=floor.digest(movie), trace_sha256=proof, changed_rows=changed,
                matched_samples=len(native), playable_eight_one=playable)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("scout", "report"))
    stage = parser.parse_args().stage
    OUT.mkdir(parents=True, exist_ok=True)
    cases = {"one-row": one_row(), "cap-coast": {"coast-7657-59": {f: B for f in range(7657, 7660)}}}
    assert sum(map(len, cases.values())) <= 350
    parents, receipt, reports, traces = {}, {}, defaultdict(list), {}
    controls = {}
    for name in MOVIES:
        parents[name], sha = control(name)
        controls[name] = dict(movie_sha256=floor.digest(MOVIES[name]), trace_sha256=sha,
                              samples={f: sample(f, parents[name][f]) for f in SAMPLES})
    for label, name, first, budget in (("one-row", "e122", 7620, 45_000), ("cap-coast", "e311", 7656, 8_000)):
        traces[label], receipt[label] = replay(label, name, first, cases[label], budget, parents[name])
        reports[name] = compare(label, cases[label], traces[label], parents[name])
    if stage == "report":
        label = "follow"
        cases[label] = follow_cases(reports["e122"])
        assert 0 < len(cases[label]) <= 24
        traces[label], receipt[label] = replay(label, "e122", 7599, cases[label], 11_000, parents["e122"])
        reports["e122"].extend(compare(label, cases[label], traces[label], parents["e122"]))
    floor.report(OUT / "all-results.json", reports)
    outcome = dict(controls=controls, batches=receipt, comparisons={}, early_mouth=[])
    for name, observed in reports.items():
        top = sorted((item for item in observed if item["ranked"]),
                     key=lambda item: (item["west_gain_sixteenths"][CHECK], item["west_gain_sixteenths"][7688]), reverse=True)
        qualified = [item for item in observed if item["early_mouth"]]
        leader = pin(name, top[0], traces) if stage == "report" and top and top[0]["west_gain_sixteenths"][CHECK] > 0 else None
        outcome["early_mouth"].extend(qualified)
        outcome["comparisons"][name] = dict(schedules=len(observed), live_latches=len(top),
                                           positive_approaches=sum(item["west_gain_sixteenths"][CHECK] > 0 for item in top),
                                           leader=leader, top=top[:3])
    floor.report(OUT / f"{stage}.json", outcome)
    print(json.dumps(outcome, indent=2))


if __name__ == "__main__":
    main()
