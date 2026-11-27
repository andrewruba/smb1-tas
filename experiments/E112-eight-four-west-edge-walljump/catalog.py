#!/usr/bin/env python3
"""Verify six NES foothold batches and check eligible grounded tails."""

from collections import Counter
import csv
import json
import sys

from scout import HERE, OUT, ROOT, SUPPORTS, digest


sys.path.insert(0, str(ROOT / "experiments/E102-eight-four-delayed-wall-landing"))
from model import LAST, MOUTH, NEAR, maximum_motion, screen, step  # noqa: E402


FIELDS = {"speed": 0x57, "force": 0x705, "absolute": 0x700, "facing": 0x33,
          "moving": 0x45, "running_speed": 0x703, "running_timer": 0x783,
          "friction_hi": 0x701, "friction_lo": 0x702, "max_right": 0x456}
REPLAY_FIELDS = {"x_page": 0x6D, "x": 0x86, "x_sub": 0x400, "x_speed": 0x57,
                 "x_force": 0x705, "x_absolute": 0x700, "facing": 0x33,
                 "moving": 0x45, "y": 0xCE, "y_speed": 0x9F, "state": 0x1D,
                 "collision": 0x490, "side_timer": 0x785, "engine": 0x0E,
                 "ud": 0x0B}
REPLAYS = {
    "early": ("west160", "h1-3011", "early-pipe-top.fm2"),
    "closest": ("west72", "h4-3311", "closest-flight.fm2"),
}


def rows(path):
    with path.open(newline="") as stream:
        yield from csv.DictReader(stream)


def x256(ram):
    return (ram[0x6D] * 256 + ram[0x86]) * 256 + ram[0x400]


def signed(n):
    return n if n < 128 else n - 256


def flat(ram):
    return (ram[0x0E], ram[0x1D], ram[0xCE], ram[0x490]) == (8, 0, 64, 255)


def state(ram):
    observed = {name: ram[address] for name, address in FIELDS.items()}
    observed["x256"] = x256(ram)
    observed["speed"] = signed(observed["speed"])
    return observed


def point(trial, frame, ram):
    return dict(trial=trial, frame=frame, x=x256(ram) / 256, y=ram[0xCE],
                raw_x=signed(ram[0x57]), state=ram[0x1D], collision=ram[0x490],
                side_timer=ram[0x785], ud=ram[0x0B])


def completed(seed):
    directory = OUT / f"scout-{seed}-001"
    run = json.loads((directory / "run.json").read_text())
    assert run["status"] == "complete" and run["counters"]["control_replays"] == 1
    for file_name in ("trace.csv", "milestones.csv"):
        assert digest(directory / file_name) == run["outputs_sha256"][file_name]
    return directory, run


def replay(label, seed, trial, movie_name, observations, run):
    folder = OUT / f"fceux-{label}-001"
    result = json.loads((folder / "validation.json").read_text())
    assert result["status"] == "complete"
    assert digest(folder / "trace.csv") == result["trace_sha256"]
    assert digest(HERE / "candidates" / movie_name) == result["hashes"]["movie"]
    assert result["hashes"]["movie"] == run["candidate_sha256"][f"{trial}.fm2"]
    native = observations[seed, trial]
    trace = {int(row["frame"]): row for row in rows(folder / "trace.csv")}
    for frame, ram in native.items():
        assert all(int(trace[frame][f]) == ram[a] for f, a in REPLAY_FIELDS.items()), frame
    return dict(checked_fields=len(native) * len(REPLAY_FIELDS), hashes=result["hashes"],
                trace_sha256=result["trace_sha256"], checkpoints=[
                    point(trial, f, native[f]) for f in (16164, 16168, 16173, 16183)
                ])


def main():
    candidates, witnesses, hits, grounded_states = [], {}, [], {}
    verified, scored = 0, 0
    runs, batches = {}, {}
    for seed in SUPPORTS:
        directory, run = completed(seed)
        runs[seed] = run
        events = Counter()
        for row in rows(directory / "milestones.csv"):
            if row["episode_id"] != "baseline":
                events[row["milestone_id"], int(row["frame"])] += 1
        last = {}
        for row in rows(directory / "trace.csv"):
            trial, frame = row["episode_id"], int(row["frame"])
            if trial == "baseline":
                continue
            ram = bytes.fromhex(row["ram_hex"])
            if any((seed, trial) == info[:2] for info in REPLAYS.values()):
                witnesses.setdefault((seed, trial), {})[frame] = ram
            if frame == LAST and flat(ram):
                candidates.append((seed, point(trial, frame, ram)))
            if 16171 <= frame < LAST and flat(ram) and 2420 * 256 <= x256(ram) < 2445 * 256:
                current = state(ram)
                grounded_states.setdefault((frame, *current.values()), (frame, current, seed, trial))
            prev = last.get(trial)
            if 16171 <= frame <= LAST and prev is not None and flat(prev) and flat(ram):
                raw = ram[0x6FC]
                pad = "".join(c if raw & (1 << i) else "." for i, c in enumerate("RLDUTSBA"))
                assert step(state(prev), pad) == state(ram), (seed, trial, frame)
                verified += 1
            last[trial] = ram
        batches[seed] = dict(source=run["source"], counters=run["counters"],
                             milestones={f"{kind}/{frame}": count
                                         for (kind, frame), count in sorted(events.items())})
    evaluated, transitions, optimistic_x = 0, 0, 0
    for frame, initial, seed, trial in grounded_states.values():
        ceiling = initial["x256"] + maximum_motion(initial["speed"], LAST - frame)
        optimistic_x = max(optimistic_x, ceiling)
        if ceiling < NEAR:
            continue
        evaluated += 1
        count, _, leaders = screen(frame, initial)
        transitions += count
        hits.extend(dict(seed=seed, trial=trial, frame=frame, pad=pad, x=s["x256"] / 256)
                    for s, pad in leaders)
    assert verified > 0
    assert max((point["x"], seed) for seed, point in candidates) == (2432.1875, "west72")
    return dict(
        batches=batches,
        closest_direct=max((p for _, p in candidates), key=lambda p: p["x"]),
        within_mouth=hits, ground_distinct_states=len(grounded_states),
        ground_transitions_verified=verified, ground_seeds_entering_tail_search=evaluated,
        ground_model_transitions=transitions, ground_optimistic_x=optimistic_x / 256,
        mouth_start=MOUTH / 256,
        replays={label: replay(label, *info, witnesses, runs[info[0]])
                 for label, info in REPLAYS.items()},
    )


if __name__ == "__main__":
    print(json.dumps(main(), indent=2))
