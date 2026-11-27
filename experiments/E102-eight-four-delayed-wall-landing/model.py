#!/usr/bin/env python3
"""Rank read-only observed 8-4 ground poses using E017's movement model."""

from csv import DictReader
from functools import lru_cache
import json
import sys

from support import OUT, ROOT, digest


sys.path.insert(0, str(ROOT / "experiments/E017-acceleration-physics/wall"))
from ground_model import FIELDS, fromrow, step


ARCHIVES = (
    "E017/wall-force-residues-001-observed",
    "E017/wall-facing-approach-001-observed",
    "E018/wall-airborne-001-observed",
    "E018/wall-upstream-001-observed",
)
WINDOW = range(16174, 16179)
LAST = 16183
NEAR = 2435 * 256 + 240
MOUTH = 2436 * 256
DOWN = "..D....."
MASKS = ("........", "R.......", ".L......", "RL......", "......B.", "R.....B.", ".L....B.", "RL....B.")


def state_key(state):
    return tuple(state[field] for field in FIELDS)


@lru_cache(maxsize=None)
def maximum_motion(speed, frames):
    """Grant two raw speed units each update, with no acceleration cost on Down."""
    speed = max(speed, 0)
    return 16 * (sum(min(40, speed + 2*i) for i in range(1, frames))
                 + min(40, speed + 2*(frames-1)))


def screen(frame, state):
    nodes = {state_key(state): (state, ())}
    transitions = 0
    for current in range(frame, LAST):
        choices = {}
        for previous, pads in nodes.values():
            if previous["x256"] + maximum_motion(previous["speed"], LAST-current) < NEAR:
                continue
            for mask in (DOWN,) if current == LAST-1 else MASKS:
                after = step(previous, mask)
                transitions += 1
                x256 = after["x256"]
                if 2420*256 <= x256 < 2445*256:
                    choices.setdefault(state_key(after), (after, (*pads, mask)))
        nodes = choices
    tied_or_better = [(s, pads) for s,pads in nodes.values() if s["x256"] >= NEAR]
    leaders = [(s, pads) for s,pads in tied_or_better if s["x256"] >= MOUTH]
    return transitions, tied_or_better, leaders


def observations():
    seeds, hashes, accepted = {}, {}, 0
    for name in ARCHIVES:
        path = ROOT / "local/experiments" / name / "checkpoints.csv"
        hashes[name] = digest(path)
        with path.open() as stream:
            for row in DictReader(stream):
                frame = int(row["frame"])
                if frame not in WINDOW or any(row[k]!=v for k,v in
                        (("world","7"),("level","3"),("engine","8"),("state","0"),
                         ("y","64"),("collision","255"),("xpage","9"))):
                    continue
                state = fromrow(row)
                if not 2420*256 <= state["x256"] < 2445*256:
                    continue
                accepted += 1
                key = frame, state_key(state)
                seeds.setdefault(key, (state, name, row["trial_id"]))
    return seeds, hashes, accepted


def main():
    seeds, hashes, accepted = observations()
    assert len(seeds) <= 1024
    leaders, tied, steps = [], 0, 0
    for (frame,_), (state, archive, trial) in seeds.items():
        count, matched, above = screen(frame, state)
        tied += bool(matched)
        steps += count
        leaders.extend(dict(archive=archive, episode=trial, branch_frame=frame,
                            start=state, x=after["x256"]/256, pads=pads) for after,pads in above)
    assert tied > 0, "The observed known near miss must survive the model screen"
    report = dict(status="complete", archive_sha256=hashes, accepted_rows=accepted,
                  distinct_start_states=len(seeds), model_updates=steps,
                  start_states_reaching_near_miss=tied, count_at_mouth=len(leaders), leaders=leaders)
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "ground-model.json").write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps({k:v for k,v in report.items() if k!="leaders"},indent=2))


if __name__ == "__main__":
    main()
