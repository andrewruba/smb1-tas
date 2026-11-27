#!/usr/bin/env python3
"""Check western-wall controller trials and score the actual pipe approaches."""

from collections import Counter
import csv
import json
import sys

from scout import HERE, OUT, ROOT, SEEDS, config, digest


sys.path.insert(0, str(ROOT / "experiments/E102-eight-four-delayed-wall-landing"))
from model import DOWN, LAST, MASKS, MOUTH, NEAR, maximum_motion, screen, state_key, step  # noqa: E402


RAM_FIELDS = {"speed": 0x57, "force": 0x705, "absolute": 0x700, "facing": 0x33,
              "moving": 0x45, "running_speed": 0x703, "running_timer": 0x783,
              "friction_hi": 0x701, "friction_lo": 0x702, "max_right": 0x456}
REPLAYS = {"fast-early-support": ("west48", "h1-0011-down", 16185, 16355),
           "closest-down": ("lip252", "h2-0011-down", 16184, 16354)}


def rows(path):
    with path.open(newline="") as stream:
        yield from csv.DictReader(stream)


def signed(raw):
    return raw if raw < 128 else raw - 256


def x256(ram):
    return (ram[0x6D] * 256 + ram[0x86]) * 256 + ram[0x400]


def state(ram):
    values = {field: ram[address] for field, address in RAM_FIELDS.items()}
    return dict(values, speed=signed(values["speed"]), x256=x256(ram))


def flat(ram):
    return (ram[0x0E], ram[0x1D], ram[0xCE], ram[0x490], ram[0x6D]) == (8, 0, 64, 255, 9)


def point(seed, trial, frame, ram):
    return dict(seed=seed, trial=trial, frame=frame, x=x256(ram) / 256,
                y=ram[0xCE], raw_x=signed(ram[0x57]), force=ram[0x705],
                player_state=ram[0x1D], collision=ram[0x490], down=ram[0x0B] & 4,
                engine=ram[0x0E], destination=ram[0x750], entrance=ram[0x751])


def scan(seed, grounded):
    folder = OUT / f"{seed}-001"
    manifest = folder / "run.json"
    run = json.loads(manifest.read_text())
    assert run["status"] == "complete" and run["config"] == config(seed)
    assert run["counters"]["control_replays"] == 1 and run["counters"]["comparison_frames"] == 23
    for name in ("trace.csv", "milestones.csv"):
        assert digest(folder / name) == run["outputs_sha256"][name]
    counts, witnesses, candidate = Counter(), {}, []
    for row in rows(folder / "milestones.csv"):
        trial, event, frame = row["episode_id"], row["milestone_id"], int(row["frame"])
        if trial == "baseline":
            continue
        counts[f"{event}/{frame}"] += 1
        observed = point(seed, trial, frame, bytes.fromhex(row["ram_hex"]))
        if event == "pipe-entry" and frame <= LAST:
            candidate.append(observed)
        elif event == "effective-down":
            if event not in witnesses or observed["x"] > witnesses[event]["x"]:
                witnesses[event] = observed
        elif event == "pipe-top":
            if event not in witnesses or (-frame, observed["x"]) > (-witnesses[event]["frame"], witnesses[event]["x"]):
                witnesses[event] = observed
        elif event == "clean-16168" and observed["y"] <= 73:
            rank = (observed["x"], observed["raw_x"], observed["force"])
            if event not in witnesses or rank > tuple(witnesses[event][key] for key in ("x", "raw_x", "force")):
                witnesses[event] = observed
    verified = 0
    last = {}
    for row in rows(folder / "trace.csv"):
        trial, frame = row["episode_id"], int(row["frame"])
        ram = bytes.fromhex(row["ram_hex"])
        if flat(ram) and 16172 <= frame < LAST and 2420 * 256 <= x256(ram) < 2445 * 256:
            model = state(ram)
            grounded.setdefault((frame, state_key(model)), (seed, trial, frame, model))
        prev = last.get(trial)
        if prev and prev[0] == frame - 1 and flat(prev[1]) and flat(ram):
            pad = "".join(button if ram[0x6FC] & (1 << bit) else "."
                          for bit, button in enumerate("RLDUTSBA"))
            assert step(state(prev[1]), pad) == state(ram), (seed, trial, frame)
            verified += 1
        last[trial] = (frame, ram)
    return dict(manifest_sha256=digest(manifest), source=run["source"], hashes=run["hashes_sha256"],
                counters=run["counters"], movies=run["distinct_movie_count"],
                trace_sha256=run["outputs_sha256"]["trace.csv"], changed_milestones=dict(sorted(counts.items())),
                best=witnesses, early_entries=candidate, checked_ground_steps=verified)


def verify(label, seed, trial, pipe_frame, ready_frame):
    folder = OUT / f"fceux-{label}-001"
    validation = json.loads((folder / "validation.json").read_text())
    native = OUT / f"{seed}-001"
    manifest = json.loads((native / "run.json").read_text())
    assert validation["status"] == "complete" and digest(folder / "trace.csv") == validation["trace_sha256"]
    assert validation["hashes"]["movie"] == manifest["candidate_sha256"][f"{trial}.fm2"]
    assert digest(HERE / "candidates" / f"{label}.fm2") == validation["hashes"]["movie"]
    measured = {int(row["frame"]): bytes.fromhex(row["ram_hex"]) for row in rows(folder / "trace.csv")}
    observed = {int(row["frame"]): bytes.fromhex(row["ram_hex"]) for row in rows(native / "trace.csv")
                if row["episode_id"] == trial}
    assert len(observed) == 13 and all(len(ram) == 2048 and measured[f] == ram for f, ram in observed.items())
    assert pipe_frame == next(f for f, ram in measured.items() if ram[0x0E] == 3)
    assert ready_frame == next(f for f, ram in measured.items() if ram[0x0E] == 8 and ram[0x6D] == 12)
    for frame in (pipe_frame, ready_frame):
        assert (measured[frame][0x750], measured[frame][0x751]) == (101, 12)
    result = dict(hashes=validation["hashes"], trace_sha256=validation["trace_sha256"],
                  matching_ram_frames=len(observed), pipe_entry=pipe_frame, fish_room_ready=ready_frame,
                  checkpoints=[point(seed, trial, f, measured[f]) for f in (16168, 16169, 16173, 16174, 16182, 16183)])
    return result, measured[16173]


def best_early_tail(ram):
    assert flat(ram)
    initial = state(ram)
    frontier, transitions = [(initial, ())], 0
    for frame in range(16174, LAST + 1):
        next_states = {}
        for old, pads in frontier:
            for pad in (DOWN,) if frame == LAST else MASKS:
                after = step(old, pad)
                transitions += 1
                key = tuple(after[field] for field in RAM_FIELDS)
                if key not in next_states or next_states[key][0]["x256"] < after["x256"]:
                    next_states[key] = after, (*pads, pad)
        frontier = next_states.values()
    best, pads = max(frontier, key=lambda entry: entry[0]["x256"])
    return dict(ground_frame=16173, maximum_x=best["x256"] / 256, pads=pads, model_updates=transitions)


def main():
    grounded, leaders, bounds = {}, [], []
    batches = {name: scan(name, grounded) for name in SEEDS["footholds"]}
    evaluated = steps = 0
    for seed, trial, frame, model in grounded.values():
        ceiling = model["x256"] + maximum_motion(model["speed"], LAST - frame)
        bounds.append(ceiling)
        if ceiling < NEAR:
            continue
        count, _, hits = screen(frame, model)
        steps += count
        evaluated += 1
        leaders.extend(dict(seed=seed, trial=trial, frame=frame, x=after["x256"] / 256, pads=pads)
                       for after, pads in hits)
    verified = {label: verify(label, *definition) for label, definition in REPLAYS.items()}
    early_tail = best_early_tail(verified["fast-early-support"][1])
    assert early_tail["maximum_x"] == 2434.9375
    return dict(batches=batches, distinct_flat_starts=len(grounded), best_optimistic_x=max(bounds) / 256,
                model_starts=evaluated, model_updates=steps, mouth_x=MOUTH / 256, model_leaders=leaders,
                best_tail_from_verified_early_support=early_tail,
                replays={label: evidence for label, (evidence, _) in verified.items()})


if __name__ == "__main__":
    print(json.dumps(main(), indent=2))
