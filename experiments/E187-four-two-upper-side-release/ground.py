#!/usr/bin/env python3
"""Check new grounded 4-2 supports with the existing NES movement calculation."""

import argparse
from collections import defaultdict
import importlib.util
import json
from pathlib import Path

from release import END, OUT, RB, ROOT, digest, edits, event, execute, job, rows


PREVIOUS = ROOT / "experiments/E147-four-two-held-camera-recovery/recover.py"
SPEC = importlib.util.spec_from_file_location("e147_movement", PREVIOUS)
MODEL = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODEL)
LIMIT = 12_000_000


def group_report(folder):
    path = folder / "run.json"
    record = json.loads(path.read_text())
    assert record["status"] == "complete" and record["counters"]["episodes"] == 513
    return record


def within_strip(ram):
    x = MODEL.physics.position(ram)
    return (ram[0x1D], ram[0xCE], ram[0x490], ram[0x723]) == (0, 112, 255, 0) and 800 * 16 <= x < 829 * 16


def scout_starts():
    old, _ = MODEL.starts()
    starts, checked = {}, 0
    folders = sorted(OUT.glob("scout-*-001"))
    assert len(folders) == 4
    for folder in folders:
        report, selected = group_report(folder), {}
        path = folder / "milestones.csv"
        assert digest(path) == report["outputs_sha256"][path.name]
        for row in rows(path):
            if row["milestone_id"] != "held-ground" or row["episode_id"] == "baseline":
                continue
            ram = bytes.fromhex(row["ram_hex"])
            if not within_strip(ram):
                continue
            state, frame = MODEL.state(ram), int(row["frame"])
            if state[2] > 681 or (frame == MODEL.CONTACT and state in old):
                continue
            record = (folder.name, row["episode_id"], frame)
            if (frame, state) not in starts:
                starts[frame, state] = record
                selected[record[1]] = frame

        path = folder / "trace.csv"
        assert digest(path) == report["outputs_sha256"][path.name]
        earlier = {}
        for row in rows(path):
            episode, frame = row["episode_id"], int(row["frame"])
            if episode not in selected or frame < selected[episode]:
                continue
            ram = bytes.fromhex(row["ram_hex"])
            previous = earlier.get(episode)
            if previous is not None and within_strip(previous) and within_strip(ram):
                args = MODEL.physics.input_class(ram[0x6FC], True, True)
                assert MODEL.advance(MODEL.state(previous), args) == MODEL.state(ram), (episode, frame)
                checked += 1
            earlier[episode] = ram
    return starts, checked


def screen():
    legacy_validation = MODEL.validate()
    starts, checked = scout_starts()
    assert not starts or checked > 0
    active, final = defaultdict(dict), {}
    transitions = 0
    for (frame, state), origin in starts.items():
        active[frame].setdefault(state, (*origin, ()))
    for frame in range(6930, 6945):
        for state, witness in active.pop(frame, {}).items():
            if state[-1] == 1:
                final.setdefault((frame, state), witness)
                continue
            for pad, args in MODEL.BUTTONS:
                outcome = MODEL.advance(state, args)
                transitions += 1
                if 800 * 16 <= outcome[0] < 829 * 16:
                    active[frame + 1].setdefault(outcome, (*witness[:-1], (*witness[-1], pad)))
        assert transitions <= LIMIT
    assert not active
    ranked = []
    for (frame, (x, motion, camera, _)), (batch, episode, branch, pads) in final.items():
        position_bound = x + sum(min(40, motion[0] + 2 * offset) for offset in range(1, END - frame + 1))
        ranked.append(dict(frame=frame, x_ticks=x, raw_speed=motion[0], camera=camera, separation=x // 16 - camera,
                           cap_bound_ticks=position_bound, batch=batch, episode=episode, branch=branch, pads=list(pads)))
    ordered = sorted(ranked, key=lambda entry: (entry["x_ticks"] - 16 * entry["camera"], entry["cap_bound_ticks"]),
                     reverse=True)
    leaders = {}
    for row in ordered:
        leaders.setdefault((row["batch"], row["episode"], row["branch"]), row)
    return dict(legacy_trace_sha256=legacy_validation, checked_native_updates=checked, new_ground_states=len(starts),
                transitions=transitions, held_states=len(final), qualified_holds=sum(r["separation"] >= 132 for r in ranked),
                leaders=list(leaders.values())[:8])


def replay(report):
    for index, row in enumerate(report["leaders"], start=1):
        folder = OUT / row["batch"]
        root = group_report(folder)
        filename = f"{row['episode']}.fm2"
        movie = folder / "candidates" / filename
        assert digest(movie) == root["candidate_sha256"][filename]
        branch, frame = row["branch"], row["frame"]
        masks = [MODEL.physics.mask(raw) for raw in row["pads"]]
        assert len(masks) == frame - branch
        trials = []
        for bridge in (6944, 6945, 6946):
            pads = masks + [RB] * (END - frame)
            pads[bridge - branch - 1] = "R.....BA"
            trials.append(dict(id=f"bridge-{bridge}", edits=edits(pads, branch)))
        events = [event("last-hold", branch + 1, END, {"0x0785": 1}), event("live-end", END, END, {})]
        execute(f"carry-{index:02d}", movie, job(branch, END, trials, events, [(branch, END)]))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("screen", "replay"))
    args = parser.parse_args()
    path = OUT / "ground-model.json"
    if args.stage == "screen":
        report = screen()
        with path.open("x") as stream:
            json.dump(report, stream, indent=2)
            stream.write("\n")
        print({key: value for key, value in report.items() if key != "leaders"}, flush=True)
    else:
        replay(json.loads(path.read_text()))


if __name__ == "__main__":
    main()
