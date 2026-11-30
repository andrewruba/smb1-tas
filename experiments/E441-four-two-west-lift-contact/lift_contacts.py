#!/usr/bin/env python3
"""Replay original NES 4-2 controller schedules around the descending lift."""

import argparse
from collections import defaultdict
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
OUT = ROOT / "local/experiments/E441"
E130 = HERE.parent / "E130-four-two-shelf-descent"
ARCHIVE = ROOT / "local/experiments/E130"
HELPER = HERE.parent / "E400-four-two-west-pipe-lip-jump/floor.py"
spec = importlib.util.spec_from_file_location("lift_movie_helpers", HELPER)
helper = importlib.util.module_from_spec(spec)
spec.loader.exec_module(helper)
stairs = helper.stairs

ROUTES = {
    "fast-far-floor": (6953, 7044, 6955, 6962),
    "upper-strip-transfer": (6968, 6982, 6970, 6979),
    "earlier-thin-strip": (6968, 6982, 6970, 6979),
}
LAST, PACE_DATE, PACE_X16 = 7044, 7152, 21386
R, L, B, A = 1, 2, 64, 128
EDIT_MASK = R | L | B | A
HOLDS = (1, 2, 4, 6, 8, 12, 16, 20, 26)


def decode(bitmap):
    return sum(1 << i for i, c in enumerate(bitmap) if c != ".")


def signed(raw):
    return raw if raw < 128 else raw - 256


def observe(f, ram):
    x = (ram[0x6D] * 256 + ram[0x86]) * 16 + (ram[0x400] >> 4)
    camera = ram[0x71A] * 256 + ram[0x71C]
    assert ram[0x400] % 16 == 0
    lift = [i for i in range(6) if ram[0x0F + i] and ram[0x16 + i] == 0x27]
    slot = lift[0] if len(lift) == 1 else None
    bounds, lift_flag = None, None
    if slot is not None:
        offset = 0x4AC + 4 * (slot + 1)
        bounds = list(ram[offset:offset + 4])
        lift_flag = ram[0x3A2 + slot]
    country = (ram[0x75F], ram[0x75C], ram[0x770], ram[0x772], ram[0x0E], ram[0xB5])
    return dict(frame=f, x16=x, y=ram[0xCE], yfrac=ram[0x416], camera=camera, gap=x // 16 - camera,
                raw=signed(ram[0x57]), cache=ram[0x700], vy=signed(ram[0x9F]), force=ram[0x705],
                side_timer=ram[0x785], sides=ram[0x490], grounded=ram[0x1D] == 0,
                live=country == (3, 1, 1, 3, 8, 1), active=slot, lift_box=bounds, lift_flag=lift_flag,
                player_box=list(ram[0x4AC:0x4B0]), pad=ram[0x6FC])


def west_stop(before, row):
    if not row["live"] or row["lift_box"] is None or row["side_timer"] != 16 or row["raw"] != 0:
        return None
    pl, pt, pr, pb = row["player_box"]
    ll, lt, lr, lb = row["lift_box"]
    pre = row["x16"] + 16
    if (not 927 * 16 <= pre < 935 * 16 or not 0 <= pr - ll < 8 or pt > lb
            or pb < lt or row["sides"] & R or row["lift_flag"] != 0xFF):
        return None
    # PlatformSideCollisions is selected only after the top-support test.
    if pb - lt < 6 and row["vy"] >= 0:
        return None
    travel = pre - before["x16"]
    if not 0 <= travel <= 40 or pr - pl != 10:
        return None
    return dict(row, pre_x16=pre, pre_gap=pre // 16 - row["camera"], incoming_raw=travel)


def summarize(trace):
    rows = {f: observe(f, ram) for f, ram in trace.items()}
    side = [stop for f, row in rows.items() if f - 1 in rows and (stop := west_stop(rows[f - 1], row))]
    shore = next((row for row in rows.values() if row["live"] and row["x16"] >= 996 * 16
                  and row["grounded"] and row["y"] in (176, 192) and row["lift_flag"] in (0xFF, None)), None)
    tops = [row for row in rows.values() if row["active"] is not None and row["active"] == row["lift_flag"]]
    end = rows[LAST]
    projection = end["x16"] + (PACE_DATE - LAST) * 40 if end["live"] else None
    return dict(start=rows[min(rows)], end=end, side=side, first_shore=shore,
                top_range=[tops[0]["frame"], tops[-1]["frame"]] if tops else None,
                peak_gap_after_side=max((row["gap"] for row in rows.values()
                                         if row["live"] and side and row["frame"] >= side[0]["frame"]), default=None),
                cap_projection_x16=projection)


def schedules(route, movie):
    first, _, start_jump, stop_jump = ROUTES[route]
    original = stairs.movie_pads(movie)
    states = {f: decode(original[f - 1]) for f in range(first + 1, LAST + 1)}
    base = {f: (mask & ~EDIT_MASK) | R | B for f, mask in states.items()}
    options = {"no-jump": base}
    for launch, hold, prep in product(range(start_jump, stop_jump + 1), HOLDS, (False, True)):
        pads = dict(base)
        for f in range(launch, launch + hold):
            pads[f] |= A
        if prep:
            pads[launch - 1] = (pads[launch - 1] & ~R) | L
        options[f"a{hold}-on-{launch}" + ("-left-prep" if prep else "")] = pads
    if route == "fast-far-floor":
        for start, length in product((6961, 6963, 6965, 6967), (2, 4, 6, 8)):
            pads = dict(base)
            for f in range(start, start + length):
                pads[f] = (pads[f] & ~R) | L
            options[f"brake-{start}-{length}"] = pads

    seen = {tuple(states.values())}
    result = []
    for name, pads in options.items():
        row = tuple(pads.values())
        if row not in seen:
            seen.add(row)
            result.append(stairs.edited_trial(name, pads, original))
    return result


def replay(label, movie, first, trials, expected):
    folder = OUT / label
    config_file = OUT / f"{label}.json"
    budget = first + (len(trials) + 2) * (LAST - first)
    shore = dict(id="live-far-shore", kind="diagnostic", start_frame=6990, end_frame=LAST,
                 when={"0x000e": 8, "0x001d": 0, "0x00b5": 1, "0x00ce": 176,
                       "0x006d": 3})
    config = dict(schema_version=2, branch_frame=first, end_frame=LAST, trials=trials,
                  milestones=[shore], references={}, continuations=[],
                  trace_windows=[dict(start_frame=first, end_frame=LAST)],
                  limits=dict(max_episodes=len(trials) + 1, max_emulated_frames=budget))
    stairs.validate_config(config, stairs.h.read_movie(movie)[3])
    if not folder.exists():
        helper.report(config_file, config)
        subprocess.run([sys.executable, "-B", str(ROOT / "scripts/try_inputs_v2.py"), "--movie", str(movie),
                        "--config", str(config_file), "--out", str(folder), "--timeout", "180"],
                       check=True, cwd=ROOT, stdout=sys.stderr)
    receipt = helper.load(folder / "run.json")
    assert receipt["status"] == "complete" and receipt["config"] == config
    counters = receipt["counters"]
    settings = helper.load(ROOT / "toolchain.json")
    hashes = receipt["hashes_sha256"]
    assert counters["control_replays"] == 1 and counters["episodes"] == len(trials) + 1
    assert counters["emulated_frames"] <= budget
    assert hashes["movie"] == helper.digest(movie)
    assert hashes["rom"] == settings["baseline"]["rom_file_sha256"]
    assert hashes["runner"] == helper.digest(ROOT / settings["nesl"]["executable_path"])
    trace_path = folder / "trace.csv"
    trace_hash = helper.digest(trace_path)
    assert receipt["outputs_sha256"][trace_path.name] == trace_hash
    grouped = defaultdict(dict)
    for row in stairs.rows(trace_path):
        grouped[row["episode_id"]][int(row["frame"])] = bytes.fromhex(row["ram_hex"])
    assert set(grouped) == {trial["id"] for trial in trials} | {"baseline"}
    assert all(list(rows) == list(range(first, LAST + 1)) for rows in grouped.values())
    control = grouped["baseline"]
    assert all(control[f] == ram for f, ram in expected.items())
    assert all(rows[first] == control[first] for rows in grouped.values())
    return grouped, dict(counters=counters, trace_sha256=trace_hash, movie_sha256=hashes["movie"],
                         config_sha256=hashes["config"], checked_control_samples=len(expected))


def movie_for(label, case):
    folder = OUT / label
    movie = folder / "candidates" / f"{case}.fm2"
    assert helper.load(folder / "run.json")["candidate_sha256"][movie.name] == helper.digest(movie)
    return movie


def run_initial():
    packs = {}
    for route, (first, last_pinned, *_dates) in ROUTES.items():
        movie = E130 / "candidates" / f"{route}.fm2"
        pinned, trace_hash = stairs.pinned(ARCHIVE / f"fceux-{route}-001", movie, first, last_pinned)
        trials = schedules(route, movie)
        grouped, checks = replay(route, movie, first, trials, pinned)
        summaries = {case: summarize(trace) for case, trace in grouped.items()}
        packs[route] = dict(summaries=summaries, trials=trials, checks=dict(checks, pinned_trace_sha256=trace_hash),
                            grouped=grouped)
    assert sum(len(p["trials"]) for p in packs.values()) <= 524
    assert sum(p["checks"]["counters"]["emulated_frames"] for p in packs.values()) <= 65_000
    return packs


def contact_leaders(packs):
    candidates = []
    for route, pack in packs.items():
        for case, result in pack["summaries"].items():
            if case != "baseline" and result["side"] and result["first_shore"] and result["end"]["live"]:
                candidates.append((route, case, result))
    ordered = sorted(candidates, key=lambda entry: (entry[2]["end"]["gap"] >= 132,
                      entry[2]["side"][0]["frame"] <= 6980,
                      entry[2]["cap_projection_x16"], entry[2]["end"]["gap"]), reverse=True)
    picks = []
    for item in ordered:
        if item[0] not in {row[0] for row in picks}:
            picks.append(item)
        if len(picks) == 2:
            break
    return picks


def coast(packs):
    outputs, groups = {}, {}
    for route, case, result in contact_leaders(packs):
        movie = movie_for(route, case)
        trace = packs[route]["grouped"][case]
        stop = result["side"][0]["frame"]
        original = stairs.movie_pads(movie)
        eligible = [f for f, ram in trace.items() if min(trace) < f < stop and ram[0x1D] != 0
                    and trace[f - 1][0x1D] != 0 and trace[f - 1][0x57] == ram[0x57] == 40
                    and decode(original[f - 1]) & (R | L) == R][-8:]
        if not eligible:
            continue
        trials = [stairs.edited_trial(f"coast-{length}",
                                     {f: decode(original[f - 1]) & ~R for f in eligible[-length:]}, original)
                  for length in range(1, len(eligible) + 1)]
        label = f"{route}-coast"
        grouped, checks = replay(label, movie, eligible[0] - 1, trials,
                                 {f: ram for f, ram in trace.items() if f >= eligible[0] - 1})
        paid = {identifier: summarize(rows) for identifier, rows in grouped.items()}
        gains = {}
        for identifier, item in paid.items():
            if identifier == "baseline" or not item["first_shore"] or not item["end"]["live"] or not item["side"]:
                continue
            if tuple(item["side"][0][k] for k in ("frame", "pre_x16", "incoming_raw", "camera")) != tuple(
                    result["side"][0][k] for k in ("frame", "pre_x16", "incoming_raw", "camera")):
                continue
            if item["end"]["gap"] < result["end"]["gap"]:
                continue
            gains[identifier] = item["end"]["x16"] - result["end"]["x16"]
        outputs[label] = dict(parent=case, checks=checks, eligible=eligible, trials=trials, gains_x16=gains,
                              summaries=paid)
        groups[label] = grouped
    assert sum(p["checks"]["counters"]["emulated_frames"] for p in outputs.values()) <= 17_000
    assert sum(len(p["trials"]) for p in outputs.values()) <= 16
    return outputs, groups


def pin(label, case, rows, retain, end=LAST):
    movie = movie_for(label, case)
    route = label.removesuffix("-coast")
    source = E130 / "candidates" / f"{route}.fm2"
    changes = []
    date = 0
    for original, changed in zip(source.read_text().splitlines(), movie.read_text().splitlines(), strict=True):
        if not original.startswith("|"):
            assert original == changed
            continue
        date += 1
        old, new = original.split("|"), changed.split("|")
        assert old[:2] == new[:2] and old[3:] == new[3:]
        if old[2] != new[2]:
            assert ROUTES[route][0] < date <= LAST
            changes.append(dict(frame=date, buttons=new[2]))
    first = min(rows)
    folder = OUT / f"fceux-{label}-{case}"
    validation = folder / "validation.json"
    if validation.exists() and helper.load(validation)["status"] != "complete":
        folder = OUT / f"fceux-{label}-{case}-retry"
    if not folder.exists():
        subprocess.run([sys.executable, "-B", str(helper.VERIFY), "--movie", str(movie), "--out", str(folder),
                        "--start", str(first), "--end", str(end)], cwd=ROOT,
                       env=dict(os.environ, QT_QPA_PLATFORM="minimal", SDL_VIDEODRIVER="dummy"), check=True,
                       stdout=sys.stderr)
    pinned, sha = stairs.pinned(folder, movie, first, end)
    assert all(pinned[f] == ram for f, ram in rows.items())
    result = dict(label=label, trial=case, movie_sha256=helper.digest(movie), trace_sha256=sha,
                  matching_samples=len(rows), end_frame=end, edits=changes)
    if end > LAST:
        result["suffix"] = {f: dict(observe(f, ram), engine=ram[0x0E], pointer=ram[0x750],
                                   entrance=ram[0x751], enemy_offset=ram[0x739], parser_task=ram[0x71F],
                                   interval=ram[0x77F],
                                   scroll=signed(ram[0x6FF]), occupied=sum(bool(x) for x in ram[0x0F:0x15]),
                                   plants=[(ram[0x6E + i] * 256 + ram[0x87 + i], ram[0xCF + i])
                                           for i in range(6) if ram[0x0F + i] and ram[0x16 + i] == 13])
                            for f, ram in pinned.items() if f in (7045, 7070, 7110, 7152, 7156, 7160, 7161, 7163)}
    if retain:
        stem = f"{label}-{case}"
        if end > LAST:
            stem = "lift-fast-shore"
        elif label.endswith("-coast"):
            stem = "lift-west-coast"
        path = HERE / "candidates" / f"{stem}.fm2"
        path.parent.mkdir(exist_ok=True)
        shutil.copyfile(movie, path)
        result["retained_movie"] = str(path.relative_to(HERE))
    return result


def compact(packs, coasts, coast_groups, pinned):
    routes, pins = {}, []
    for route, pack in packs.items():
        checked = pack["summaries"]
        baseline = checked["baseline"]
        with_contact = [r for r in checked.values() if r["side"]]
        with_shore = [r for r in with_contact if r["first_shore"]]
        best = {}
        for case, row in checked.items():
            if case == "baseline" or not row["first_shore"] or not row["end"]["live"]:
                continue
            gap = row["end"]["gap"]
            if gap not in best or row["end"]["x16"] > best[gap]["result"]["end"]["x16"]:
                best[gap] = dict(trial=case, result=row)
        routes[route] = dict(trials=len(pack["trials"]), checks=pack["checks"], baseline=baseline,
                             with_contact=len(with_contact), contacts_by_6980=sum(r["side"][0]["frame"] <= 6980 for r in with_contact),
                             with_contact_and_shore=len(with_shore), best_by_gap=best,
                             earliest_contact=min((r["side"][0] for r in with_contact), key=lambda row: row["frame"], default=None))
    results = {name: {k: v for k, v in report.items() if k != "summaries"} for name, report in coasts.items()}
    winners = []
    for label, result in coasts.items():
        winners.extend((gain, label, case) for case, gain in result["gains_x16"].items() if gain > 0)
    if winners:
        gain, label, case = max(winners)
        results[label]["best_gain"] = dict(trial=case, gain_x16=gain, result=coasts[label]["summaries"][case])
        if pinned:
            pins.append(pin(label, case, coast_groups[label][case], True))
    if pinned:
        fast = [(row["result"]["end"]["x16"], label, row["trial"]) for label, pack in routes.items()
                for gap, row in pack["best_by_gap"].items() if gap == 131 and row["result"]["end"]["raw"] == 40
                and row["result"]["cap_projection_x16"] >= PACE_X16
                and not row["result"]["side"] and not pack["baseline"]["end"]["live"]]
        if fast and len(pins) < 2:
            _, label, case = max(fast)
            pins.append(pin(label, case, packs[label]["grouped"][case], True, end=7163))
        for route, case, result in contact_leaders(packs)[:2 - len(pins)]:
            baseline = packs[route]["summaries"]["baseline"]
            retain = (result["end"]["gap"] > baseline["end"]["gap"]
                      and result["first_shore"] is not None and result["end"]["live"])
            pins.append(pin(route, case, packs[route]["grouped"][case], retain))
    return dict(routes=routes, coasts=results, pinned=pins)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--screen-only", action="store_true")
    args = parser.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    packs = run_initial()
    coasts, coast_groups = coast(packs)
    helper.report(OUT / "all-scores.json", {k: p["summaries"] for k, p in packs.items()})
    report = compact(packs, coasts, coast_groups, pinned=not args.screen_only)
    print(json.dumps(report, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
