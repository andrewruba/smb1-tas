#!/usr/bin/env python3
"""Compare the remaining measured 4-2 floor poses at one-sixteenth cuts."""

import argparse
from concurrent.futures import ProcessPoolExecutor
import json
from pathlib import Path
import sys


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = ROOT / "local/experiments/E502"

sys.path.insert(0, str(HERE.parent / "E488-four-two-first-shelf-sixteenths"))
import first_shelf as scout


def inputs():
    steering = scout.continuous.previous_search
    movies, phases, samples, receipt = steering.controls()
    _, control_receipts = scout.continuous.controls()
    previous, _ = scout.inputs()
    known = {scout.observe(raw) for _, raw in previous.values()}
    roots = {}
    for name, movie in movies.items():
        state, _ = phases[name]
        if state in known:
            continue
        raw = samples[name]
        assert scout.observe(raw) == state
        roots[name] = movie, raw
        known.add(state)
    assert len(roots) == 12 and "speed" in roots
    speed = control_receipts["speed"]
    assert speed["updates"] == 28 and speed["reason"]["frame"] == 6825
    archive = steering.OUT.parent / "E294/direct-recovery"
    rows, trace = scout.carry.pin_samples(roots["speed"][0], archive)
    assert trace == speed["trace_sha256"] and roots["speed"][1] == rows[6796]
    from_before = scout.shelf.terrain(rows[6824])
    to_after = scout.shelf.terrain(rows[6825])
    tiles = {str(cell): [old, to_after[cell]] for cell, old in from_before.items()
             if to_after[cell] != old}
    stock = dict(speed, e294_head=sorted(tiles.items()),
                 head_in=scout.continuous.position_summary(6824, scout.observe(rows[6824])),
                 head_out=scout.continuous.position_summary(6825, scout.observe(rows[6825])),
                 endpoint=scout.continuous.position_summary(6843, scout.observe(rows[6843])))
    return roots, dict(stock=stock, launch_updates=receipt["launch_updates_checked"],
                       floor_trace_sha256=receipt["floor_trace_sha256"],
                       launch_trace_sha256=receipt["launch_trace_sha256"], excluded_E488=len(previous))


def compare(roots, processes):
    with ProcessPoolExecutor(max_workers=processes) as pool:
        tasks = {arm: [pool.submit(scout.compare, name, raw, x, gap)
                       for name, (_, raw) in roots.items()]
                 for arm, (x, gap) in scout.SCREENS.items()}
        return {arm: [task.result() for task in jobs] for arm, jobs in tasks.items()}


def qualify(runs):
    leaders = [(name, False, row["root"], row_lead) for name, rows in runs.items()
               for row in rows for row_lead in row["candidates"]]
    heads = [(name, True, row["root"], row_lead) for name, rows in runs.items()
             for row in rows for row_lead in row["heads"]]
    choices = leaders + heads
    choices.sort(key=lambda item: (item[1], -item[3].get("upper_x", item[3]["x"])))
    if choices:
        return choices[:2]
    contacts = [(name, True, row["root"], row["best_head"]) for name, rows in runs.items()
                for row in rows if row["best_head"]]
    return sorted(contacts, key=lambda item: (-item[3]["upper_x"], item[3]["frame"]))[:1]


def compact(rows, arm):
    target, gap = scout.SCREENS[arm]
    roots = [{key: value for key, value in row.items() if key not in ("best_head", "heads", "candidates")}
             | {"head_upper_x": row["best_head"]["upper_x"] if row["best_head"] else None,
                "head_leads": len(row["heads"]), "dry_leads": row["candidates"]} for row in rows]
    return dict(target_x=target / 16, gap=gap, roots=roots,
                advances=sum(row["advances"] for row in rows),
                mutable=sum(row["mutable"] for row in rows),
                late_frame=max(row["last_frame"] for row in rows),
                peak=max(row["width"] for row in rows))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--jobs", type=int, default=2)
    parser.add_argument("--pin", action="store_true")
    args = parser.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    roots, receipt = inputs()
    runs = compare(roots, args.jobs)
    scout.OUT, scout.HERE = OUT, HERE
    pinned = [scout.playback(name, index, *roots[name], lead, head, *scout.SCREENS[arm])
              for index, (arm, head, name, lead) in enumerate(qualify(runs), 1)] if args.pin else []
    print(json.dumps(dict(controls=receipt, screens={arm: compact(rows, arm) for arm, rows in runs.items()},
                          pinned=pinned), indent=2))


if __name__ == "__main__":
    main()
