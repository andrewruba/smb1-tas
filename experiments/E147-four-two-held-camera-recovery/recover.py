#!/usr/bin/env python3
"""Compare grounded recovery before the stock NES 4-2 screen scroll resumes."""

import argparse
import csv
import importlib.util
from itertools import groupby
import json
from pathlib import Path
import subprocess
import sys


ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "local/experiments/E147"
ARCHIVE = ROOT / "local/experiments/E130/later-upper-001"
CONTROL = ROOT / "local/experiments/E130/fceux-later-upper-transfer-001"
MOVIE = ROOT / "experiments/E130-four-two-shelf-descent/candidates/early-shelf-ground.fm2"
MOVIE_SHA = "65669e2b491a168e0289148222e5e86699d0b5f7e17d3488f5490a672f17c5e6"
START, CONTACT, END = 6896, 6934, 6943
SHARED = ROOT / "experiments/E121-four-two-opening-acceleration/opening.py"
spec = importlib.util.spec_from_file_location("opening_e121", SHARED)
physics = importlib.util.module_from_spec(spec)
spec.loader.exec_module(physics)
BUTTONS = tuple((raw, physics.input_class(raw, True, True)) for raw in physics.RAW_MASKS)
ROOM = {"0x075f": 3, "0x075c": 1, "0x0770": 1, "0x0772": 3, "0x074e": 2,
        "0x000e": 8, "0x0750": 47, "0x0751": 0}


def state(ram):
    return (physics.position(ram), physics.ram_state(ram), ram[0x71a] * 256 + ram[0x71c], ram[0x785])


def advance(current, arguments):
    x, motion, camera, timer = current
    move = physics.advance(motion, arguments)
    pos = x + move[0]
    timer = max(0, timer - 1)
    integer_movement = pos // 16 - x // 16
    relative = x // 16 - camera
    if timer == 0 and relative >= 80 and integer_movement > 0:
        camera += integer_movement - int(relative < 112 and integer_movement >= 2)
    return pos, move, camera, timer


def rows(path):
    with path.open(newline="") as stream:
        yield from csv.DictReader(stream)


def validate():
    path = CONTROL / "trace.csv"
    report = json.loads((CONTROL / "validation.json").read_text())
    assert report["status"] == "complete" and physics.digest(path) == report["trace_sha256"]
    ram = {int(row["frame"]): bytes.fromhex(row["ram_hex"]) for row in rows(path)
           if CONTACT <= int(row["frame"]) <= END}
    for frame in range(CONTACT + 1, END + 1):
        before, after = ram[frame - 1], ram[frame]
        assert all((r[0x1d], r[0xce], r[0x490], r[0x723]) == (0, 112, 255, 0) for r in (before, after))
        assert before[0x755] == state(before)[0] // 16 - state(before)[2]
        assert advance(state(before), physics.input_class(after[0x6fc], True, True)) == state(after), frame
    return report["trace_sha256"]


def starts():
    run = json.loads((ARCHIVE / "run.json").read_text())
    path = ARCHIVE / "milestones.csv"
    assert run["status"] == "complete" and physics.digest(MOVIE) == MOVIE_SHA
    assert physics.digest(path) == run["outputs_sha256"][path.name] == "208ec1729115fb836451c7ece96c6ded3130cfc5126b830eab636e4fa102208b"
    active, qualifying = {}, 0
    for row in rows(path):
        if row["milestone_id"] != "lower-strip" or row["episode_id"] == "baseline":
            continue
        ram = bytes.fromhex(row["ram_hex"])
        assert int(row["frame"]) == CONTACT and (ram[0x490], ram[0x723]) == (255, 0)
        assert ram[0x755] == state(ram)[0] // 16 - state(ram)[2]
        active.setdefault(state(ram), (row["episode_id"], b""))
        qualifying += 1
    return active, qualifying


def screen():
    trace_hash = validate()
    active, archive_count = starts()
    distinct_starts = len(active)
    final, transitions = {}, 0
    for frame in range(CONTACT + 1, 6940):
        following = {}
        for before, (label, pads) in active.items():
            for raw, arguments in BUTTONS:
                after = advance(before, arguments)
                transitions += 1
                if not 800 * 16 <= after[0] < 829 * 16:
                    continue
                witness = label, pads + bytes((raw,))
                if after[-1] == 1:
                    final.setdefault((frame, after), witness)
                else:
                    following.setdefault(after, witness)
        active = following
        assert transitions <= 12_000_000, (frame, transitions)
    ranked = []
    for (frame, after), (label, pads) in final.items():
        x, motion, camera, _ = after
        forward = x + sum(min(40, motion[0] + 2 * step) for step in range(1, 6983 - frame))
        ranked.append(dict(frame=frame, x_ticks=x, motion=list(motion), camera=camera,
                           separation=x // 16 - camera, bound_ticks=forward, origin=label, pads=list(pads)))
    leaders = sorted(ranked, key=lambda item: (item["x_ticks"] - 16 * item["camera"],
                                              item["bound_ticks"]), reverse=True)[:16]
    return dict(control_trace_sha256=trace_hash, archive_poses=archive_count, distinct_starts=distinct_starts,
                transitions=transitions, final_states=len(final), qualifying=sum(r["separation"] >= 132 for r in ranked),
                leaders=leaders)


def replay(report):
    manifest = json.loads((ARCHIVE / "run.json").read_text())
    trials = []
    for index, lead in enumerate(report["leaders"], 1):
        movie = ARCHIVE / "candidates" / f"{lead['origin']}.fm2"
        assert physics.digest(movie) == manifest["candidate_sha256"][movie.name]
        original = [row.split("|")[2] for row in movie.read_text().splitlines() if row.startswith("|")]
        pads = original[START:CONTACT] + [physics.mask(raw) for raw in lead["pads"]]
        pads.extend(["R.....B."] * (END - lead["frame"]))
        assert len(pads) == END - START
        frame, edits = START + 1, []
        for mask, group in groupby(pads):
            length = sum(1 for _ in group)
            edits.append(dict(frame=frame, length=length, buttons=mask))
            frame += length
        trials.append(dict(id=f"restore-{index:02d}", edits=edits))
    events = [dict(id="last-hold", kind="diagnostic", start_frame=6935, end_frame=6939,
                   when={**ROOM, "0x001d": 0, "0x00ce": 112, "0x0785": 1})]
    job = dict(schema_version=2, branch_frame=START, end_frame=END, trials=trials,
               milestones=events, references={}, continuations=[],
               trace_windows=[dict(start_frame=CONTACT, end_frame=END)],
               limits=dict(max_episodes=len(trials) + 1,
                           max_emulated_frames=START + (len(trials) + 2) * (END - START)))
    cfg = OUT / "recover.json"
    with cfg.open("x") as stream:
        json.dump(job, stream, indent=2)
        stream.write("\n")
    subprocess.run([sys.executable, "scripts/try_inputs_v2.py", "--movie", str(MOVIE),
                    "--config", str(cfg), "--out", str(OUT / "recover-001"), "--timeout", "180"],
                   cwd=ROOT, check=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("screen", "replay"))
    args = parser.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    path = OUT / "recover-model.json"
    if args.stage == "screen":
        report = screen()
        with path.open("x") as stream:
            json.dump(report, stream, indent=2)
            stream.write("\n")
        print({key: value for key, value in report.items() if key != "leaders"}, flush=True)
        print(report["leaders"][:2], flush=True)
    else:
        replay(json.loads(path.read_text()))


if __name__ == "__main__":
    main()
