#!/usr/bin/env python3
"""Run the six agreed controller schedules and their conditional turn."""

import argparse
from itertools import product
import json
from pathlib import Path
import subprocess
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = ROOT / "local/experiments/E617"
MOVIE = ROOT / "experiments/E128-four-two-clip-steering/candidates/upper-shelf-run.fm2"
ARCHIVE = ROOT / "local/experiments/E128/fceux-upper-shelf-001"
FIRST, CUTOFF, TURN, CHECK_FROM = 6755, 6777, 6789, 6768

sys.path.insert(0, str(HERE.parent / "E320-four-two-fast-release-source"))
import carry


def job():
    trials = [
        dict(id=f"jump-{frame}-a{hold}",
             edits=[dict(frame=frame, length=hold, buttons="R.....BA")])
        for frame, hold in product(range(6756, 6759), (7, 8))
    ]
    milestones, continuations = [], []
    for f in range(CHECK_FROM, CUTOFF + 1):
        event = f"west-foot-{f}"
        milestones.append(dict(
            id=event, kind="diagnostic", start_frame=f, end_frame=f,
            when={"0x075f": 3, "0x075c": 1, "0x000e": 8, "0x00b5": 1,
                  "0x001d": 0, "0x00ce": 112, "0x006d": 1, "0x0086": {"min": 0, "max": 204}},
            previous={"0x001d": {"min": 1, "max": 2}},
        ))
        for trial in trials:
            continuations.append(dict(
                id=f"turn-{f}-{trial['id']}", from_trial=trial["id"], at_milestone=event, end_frame=TURN,
                trials=[dict(id="right-then-left", edits=[
                    dict(frame=f + 1, length=1, buttons="R......."),
                    dict(frame=f + 2, length=TURN - f - 1, buttons=carry.BRAKE),
                ])],
            ))
    return dict(schema_version=2, branch_frame=FIRST, end_frame=CUTOFF, trials=trials,
                milestones=milestones, references={}, continuations=continuations,
                trace_windows=[dict(start_frame=FIRST, end_frame=TURN)],
                limits=dict(max_episodes=67, max_emulated_frames=10500))


def west_foot(ram):
    x = carry.x16(ram) // 16
    if not carry.live(ram) or ram[0x1d] or ram[0xce] != 112 or x >= 461:
        return False
    for foot in (x + 3, x + 12):
        column = foot // 16 % 32
        base = 0x500 if column < 16 else 0x5d0
        if ram[base + column % 16 + 144 - 32] in (0x52, 0x5a):
            return True
    return False


def compact(frame, ram):
    row = carry.pose(frame, ram)
    return {key: row[key] for key in ("frame", "x", "y", "camera", "speed", "state", "timer", "collision")}


def report(play):
    archive, archive_hash = carry.pin_samples(MOVIE, ARCHIVE)
    assert all(carry.live(archive[f]) for f in range(FIRST, CUTOFF + 1))
    assert (carry.x16(archive[FIRST]), archive[FIRST][0xce], archive[FIRST][0x57]) == (6329, 112, 40)
    plan, run, config = job(), OUT / "six-jumps", OUT / "six-jumps.json"
    if play:
        OUT.mkdir(parents=True, exist_ok=True)
        config.write_text(json.dumps(plan, indent=2) + "\n")
        if not run.exists():
            subprocess.run([sys.executable, "-B", str(ROOT / "scripts/try_inputs_v2.py"),
                            "--movie", str(MOVIE), "--config", str(config), "--out", str(run)],
                           cwd=ROOT, check=True, stdout=sys.stderr)
    receipt = carry.load(run / "run.json")
    assert receipt["status"] == "complete" and receipt["config"] == plan
    assert receipt["hashes_sha256"]["movie"] == carry.digest(MOVIE)
    trace_hash = carry.digest(run / "trace.csv")
    assert trace_hash == receipt["outputs_sha256"]["trace.csv"]
    data = {}
    for name, frame, ram in carry.observed(run):
        data.setdefault(name, {})[frame] = ram
    assert data.pop("baseline") == {f: archive[f] for f in range(FIRST, CUTOFF + 1)}
    rows = []
    for trial in plan["trials"]:
        name, start = trial["id"], trial["edits"][0]["frame"]
        tape = data.pop(name)
        assert list(tape) == list(range(FIRST, CUTOFF + 1))
        bump = next((f for f in range(start, CUTOFF + 1) if tape[f][0x784] == 16), None)
        landing = next((f for f in range(start, CUTOFF + 1) if tape[f - 1][0x1d] in (1, 2)
                        and west_foot(tape[f])), None)
        turn = None
        if landing is not None:
            assert landing >= CHECK_FROM
            after = data.pop(f"{name}--turn-{landing}-{name}--right-then-left")
            assert after[landing] == tape[landing] and max(after) == TURN
            correction = next((f for f in range(landing + 1, TURN + 1)
                               if after[f][0x785] == 16 and after[f][0x57] == 0
                               and after[f][0x490] & 2 == 0 and carry.x16(after[f]) > carry.x16(after[f - 1])), None)
            turn = dict(correction=compact(correction, after[correction]) if correction else None,
                        farthest_x=max(carry.x16(ram) for ram in after.values()) / 16,
                        max_side_timer=max(ram[0x785] for ram in after.values()),
                        terminal=compact(TURN, after[TURN]))
        rows.append(dict(case=name, bump=bump, landing=compact(landing, tape[landing]) if landing else None,
                         at_6777=compact(CUTOFF, tape[CUTOFF]), turn=turn))
    assert not data
    return dict(root=compact(FIRST, archive[FIRST]), movie_sha256=carry.digest(MOVIE),
                original_start_trace_sha256=archive_hash, trace_sha256=trace_hash,
                counters=receipt["counters"], trials=rows)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--play", action="store_true")
    print(json.dumps(report(parser.parse_args().play), indent=2))
