#!/usr/bin/env python3
"""Compare second-strip footings from the stock E487 post-bump shelf."""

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
OUT = ROOT / "local/experiments/E489"
ARCHIVE = OUT.parent / "E487/braked-running"
E487 = HERE.parent / "E487-four-two-first-strip-head-contact"
LABEL = "run-a3-on-6904-brake5-0"
MOVIE = ARCHIVE / "candidates" / f"{LABEL}.fm2"
VERIFY = HERE.parent / "E105-eight-four-nearer-fish/verify.py"
FIRST, BRIDGE, LIFT_START, CHECKPOINT, SHORE = 6926, 6982, 6971, 7044, 7055
RB, LB, BOTH, B = "R.....B.", ".L....B.", "RL....B.", "......B."

sys.path.insert(0, str(HERE.parent / "E320-four-two-fast-release-source"))
import carry

carry.OUT = OUT


def root():
    prior = carry.load(E487 / "evidence.json")
    receipt = carry.load(ARCHIVE / "run.json")
    sha = carry.digest(ARCHIVE / "trace.csv")
    movie_sha = carry.digest(MOVIE)
    assert receipt["status"] == "complete" and receipt["counters"]["control_replays"] == 1
    assert sha == prior["delayed_receipt"]["trace_sha256"] == receipt["outputs_sha256"]["trace.csv"]
    assert movie_sha == receipt["candidate_sha256"][MOVIE.name]
    observed = {f: ram for name, f, ram in carry.observed(ARCHIVE) if name == LABEL and f >= FIRST}
    assert observed.keys() == set(range(FIRST, 6949))
    first = carry.pose(FIRST, observed[FIRST])
    assert first == prior["selected"][LABEL]["floor"]
    assert (first["x"], first["y"], first["camera"], first["state"], first["speed"], first["timer"]) == (
        822.0625, 112, 710, 0, 40, 0)
    stop = carry.pose(6938, observed[6938])
    assert (stop["x"], stop["y"], stop["camera"], stop["speed"], stop["timer"]) == (851.0625, 132, 740, 0, 16)
    return observed, dict(movie_sha256=movie_sha, trace_sha256=sha, floor=first, west_stop=stop)


def opening():
    plans = {"no-jump": carry.route(FIRST, BRIDGE)}
    for frame, hold in product(range(6927, 6932), (1, 2, 3, 4, 6, 8, 11)):
        plans[f"j{frame}-a{hold}"] = carry.route(FIRST, BRIDGE, [(frame, hold)])
    for frame, length, (label, pad), hold in product(
        range(6927, 6930), (1, 2), (("b", B), ("lb", LB), ("both", BOTH)), (0, 1, 3, 6)
    ):
        jumps = [(frame + length, hold)] if hold else []
        plans[f"prep-{label}-{frame}x{length}-a{hold}"] = carry.route(
            FIRST, BRIDGE, jumps, [(frame, frame + length - 1, pad)])
    assert len(plans) == 108
    return plans


def score(tape):
    live = {f: carry.pose(f, ram) for f, ram in tape.items() if carry.live(ram)}
    departure = next((r for f, r in live.items() if f > FIRST and r["state"] != 0), None)
    top = next((r for r in live.values() if 852 <= r["x"] < 909 and r["y"] == 112 and r["state"] == 0), None)
    stop = next((r for r in live.values() if 849 <= r["x"] < 909
                 and r["timer"] == 16 and not r["speed"]), None)
    held = next((r for f, r in live.items() if stop and f > stop["frame"] and r["timer"] == 1), None)
    return dict(departure=departure, top=top, first_reset=stop, held=held,
                bridge=carry.pose(BRIDGE, tape[BRIDGE]), live_bridge=BRIDGE in live)


def replay(label, plans, root_samples, budget):
    window = ((FIRST, BRIDGE),)
    job = carry.job_for(MOVIE, FIRST, BRIDGE, plans.items(), window)
    assert job["limits"]["max_emulated_frames"] <= budget
    rows, receipt = carry.batch(label, MOVIE, job, True)
    control = rows.pop("baseline")
    assert all(control[f] == ram for f, ram in root_samples.items())
    assert all(ram[FIRST] == root_samples[FIRST] for ram in rows.values())
    return rows, receipt, score(control)


def recover(plans, results, opening_rows):
    def priority(name):
        sample = results[name]
        held = sample["held"]
        return (held["x"] - held["camera"] if held else -1,
                sample["live_bridge"], sample["bridge"]["x"])

    selected = {}
    for name in sorted(results, key=priority, reverse=True):
        stop = results[name]["first_reset"]
        if stop and stop["frame"] < 6955:
            f = stop["frame"]
            state = opening_rows[name][f]
            key = (f, stop["x"], stop["y"], stop["camera"], stop["collision"],
                   stop["force"], stop["moving"], stop["facing"], state[0x9F], state[0x416], state[0x70A])
            selected.setdefault(key, name)
        if len(selected) >= 3:
            break

    follow = {}
    for name, turn, (mask_label, mask), coast_to in product(
        selected.values(), (1, 2), (("lb", LB), ("both", BOTH)), (2, 4)
    ):
        reset = results[name]["first_reset"]["frame"]
        pads = list(plans[name][:reset - FIRST]) + [RB] * (BRIDGE - reset)
        for f in range(reset + 1, reset + coast_to + 1):
            pads[f - FIRST - 1] = mask if f == reset + turn else B
        follow[f"{name}-{mask_label}{turn}-coast{coast_to}"] = tuple(pads)
    assert len(follow) <= 24
    return list(selected.values()), follow


def report(group):
    holds = {n: r for n, r in group.items() if r["held"]}
    tops = {n: r for n, r in group.items() if r["top"]}
    stops = Counter((r["first_reset"]["frame"], r["first_reset"]["camera"], r["first_reset"]["y"])
                    for r in group.values() if r["first_reset"])
    cap = {n: r for n, r in group.items() if r["live_bridge"] and r["bridge"]["speed"] == 40}
    bridges = {n: r for n, r in cap.items() if r["bridge"]["x"] >= 911.625 and r["bridge"]["separation"] >= 132}
    highest = max(holds, key=lambda n: (holds[n]["held"]["x"] - holds[n]["held"]["camera"],
                                        holds[n]["bridge"]["x"]), default=None)
    earliest = min(tops, key=lambda n: (tops[n]["top"]["frame"], -tops[n]["top"]["speed"],
                                       -tops[n]["bridge"]["x"]), default=None)
    widened = max(cap, key=lambda n: (cap[n]["bridge"]["separation"], cap[n]["bridge"]["x"]), default=None)
    fastest = max(cap, key=lambda n: cap[n]["bridge"]["x"], default=None)
    return dict(trials=len(group), tops=len(tops), held_count=len(holds), cap_count=len(cap),
                stops={f"{f}/{c}/{y}": count for (f, c, y), count in sorted(stops.items())},
                qualified=list(bridges), best={k: {n: group[n]} if n is not None else None
                          for k, n in (("highest_hold", highest), ("earliest_top", earliest),
                                       ("widest_cap", widened), ("fastest_cap", fastest))})


def pin(name, expected, receipt, retain):
    label = receipt["batch"]
    path = OUT / label / "candidates" / f"{name}.fm2"
    assert receipt["candidates"][path.name] == carry.digest(path)
    for mode in ("minimal", "offscreen"):
        suffix = f"-from-{min(expected)}" if min(expected) != LIFT_START else ""
        replay_dir = OUT / f"pin-{label}-{name}{suffix}-{mode}"
        if not replay_dir.exists():
            env = dict(os.environ, QT_QPA_PLATFORM=mode, QT_STYLE_OVERRIDE="Fusion",
                       SDL_VIDEODRIVER="dummy", SDL_AUDIODRIVER="dummy")
            subprocess.run([sys.executable, "-B", str(VERIFY), "--movie", str(path), "--out", str(replay_dir),
                            "--start", str(min(expected)), "--end", str(max(expected))],
                           cwd=ROOT, check=False, env=env, stdout=sys.stderr)
        validation = replay_dir / "validation.json"
        if validation.exists() and carry.load(validation)["status"] == "complete":
            break
    else:
        raise RuntimeError(f"No complete original-start replay for {name}")
    actual, sha = carry.pin_samples(path, replay_dir)
    assert actual == expected
    candidate = None
    if retain:
        candidate = HERE / "candidates" / f"{name}.fm2"
        candidate.parent.mkdir(exist_ok=True)
        shutil.copyfile(path, candidate)
    return dict(movie_sha256=carry.digest(path), trace_sha256=sha, matched_native=len(actual),
                candidate=candidate.relative_to(HERE).as_posix() if candidate else None)


def lift_result(tape):
    first_lift = next((f for f, ram in tape.items() if carry.live(ram) and any(
        ram[0x0F + slot] and 0x24 <= ram[0x16 + slot] <= 0x2C and ram[0x3A2 + slot] < 128
        for slot in range(6))), None)
    first_shore = next((f for f, ram in tape.items() if carry.live(ram) and carry.x16(ram) >= 996 * 16
                        and ram[0xCE] == 176 and ram[0x1D] == 0), None)
    return dict(first_lift=first_lift, first_shore=first_shore, live_shore=carry.live(tape[CHECKPOINT]),
                bridge=carry.pose(BRIDGE, tape[BRIDGE]), checkpoint=carry.pose(CHECKPOINT, tape[CHECKPOINT]),
                last=carry.pose(SHORE, tape[SHORE]))


def lift_carry(receipt, name, samples):
    source = OUT / receipt["batch"] / "candidates" / f"{name}.fm2"
    assert carry.digest(source) == receipt["candidates"][source.name]
    assert samples[LIFT_START][0xCE] == 176 and samples[LIFT_START][0x1D] == 0
    plans = ((f"j{launch}-a{hold}", carry.route(LIFT_START, SHORE, [(launch, hold)]))
             for launch, hold in product(range(6972, 6977), (1, 3, 5, 7, 11, 15)))
    job = carry.job_for(source, LIFT_START, SHORE, plans, ((LIFT_START, SHORE),))
    tapes, proof = carry.batch(f"lift-{receipt['batch']}", source, job, True)
    baseline = tapes.pop("baseline")
    assert all(baseline[f] == samples[f] for f in range(LIFT_START, BRIDGE + 1))
    results = {name: lift_result(tape) for name, tape in tapes.items()}
    return tapes, proof, results


def compare_lifts(first, first_rows, first_summary, recovered, recovery_rows, recovery_summary):
    start = first_summary["best"]["widest_cap"]
    changed = recovery_summary["best"]["widest_cap"]
    if start is None or changed is None:
        return None
    initial, initial_result = next(iter(start.items()))
    later, later_result = next(iter(changed.items()))
    a, b = initial_result["bridge"], later_result["bridge"]
    if a["separation"] != b["separation"] or b["x"] <= a["x"]:
        return None

    base, rec1, summary1 = lift_carry(first, initial, first_rows[initial])
    improved, rec2, summary2 = lift_carry(recovered, later, recovery_rows[later])
    assert rec1["advances"] + rec2["advances"] <= 20_000

    def usable(result):
        r = result["checkpoint"]
        return result["live_shore"] and result["first_shore"] and r["speed"] == 40

    shared = [n for n in summary1 if usable(summary1[n]) and usable(summary2[n])]
    better = [n for n in shared if summary2[n]["checkpoint"]["x"] > summary1[n]["checkpoint"]["x"]
              and summary2[n]["checkpoint"]["separation"] >= summary1[n]["checkpoint"]["separation"]]
    selected = max(better, key=lambda name: (summary2[name]["checkpoint"]["x"],
                                            -summary2[name]["first_shore"]), default=None)
    pins = {}
    if selected:
        pins["control"] = pin(selected, base[selected], rec1, False)
        early = {f: ram for f, ram in recovery_rows[later].items() if f < LIFT_START}
        pins["changed"] = pin(selected, early | improved[selected], rec2, True)
    rec1.pop("candidates")
    rec2.pop("candidates")
    return dict(control=rec1, changed=rec2, common_cap_shores=len(shared), improved_cap_shores=len(better),
                earliest_control=min((r["first_shore"] for r in summary1.values() if usable(r)), default=None),
                earliest_changed=min((r["first_shore"] for r in summary2.values() if usable(r)), default=None),
                lift_comparison={selected: [summary1[selected], summary2[selected]]} if selected else None,
                pinned=pins)


def run():
    archived, origin = root()
    opening_plans = opening()
    rows, first, unchanged = replay("opening", opening_plans, archived, 13_100)
    results = {name: score(tape) for name, tape in rows.items()}
    selected, follow_plans = recover(opening_plans, results, rows)
    follow_receipt, follow_results, follow = None, {}, {}
    if follow_plans:
        follow, follow_receipt, _ = replay("recover", follow_plans, archived, 8500)
        follow_results = {name: score(tape) for name, tape in follow.items()}
    comparison = report(results)
    follow_summary = report(follow_results)
    pinned = {}
    for label, data, receipt, stats in (("opening", rows, first, comparison),
                                        ("recover", follow, follow_receipt, follow_summary)):
        picks = stats["qualified"][:1]
        tops = stats["best"]["earliest_top"]
        if tops and not picks:
            name, row = next(iter(tops.items()))
            if row["top"]["frame"] < 6938:
                picks.append(name)
        wide = stats["best"]["widest_cap"]
        if wide and not picks:
            name, row = next(iter(wide.items()))
            if row["bridge"]["separation"] >= 131 and row["bridge"]["x"] >= 911.625:
                picks.append(name)
        for name in picks:
            pinned[f"{label}/{name}"] = pin(name, data[name], receipt, True)
    lift = compare_lifts(first, rows, comparison, follow_receipt, follow, follow_summary)
    first.pop("candidates")
    if follow_receipt:
        follow_receipt.pop("candidates")
    return dict(root=origin, control=unchanged, opening=first, comparison=comparison,
                chosen_restarts=selected, recovery=follow_receipt, recovery_comparison=follow_summary,
                bridge_pins=pinned, lift_carry=lift)


if __name__ == "__main__":
    print(json.dumps(run(), indent=2))
