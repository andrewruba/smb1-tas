#!/usr/bin/env python3
"""Measure the stock NES 6969 jump's local movement and collision margins."""

from importlib.util import module_from_spec, spec_from_file_location
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
EXPERIMENTS = HERE.parent
OUT = ROOT / "local/experiments/E462"
SOURCE = EXPERIMENTS / "E130-four-two-shelf-descent/candidates/earlier-thin-strip.fm2"
ARCHIVE = ROOT / "local/experiments/E130/fceux-earlier-thin-strip-001"
OLD = ROOT / "local/experiments/E452/earlier-thin-strip"
OLD_CASE = "a4-on-6969-prep66"
FIRST, LAUNCH, CEILING, BRIDGE, WEST, LAST = 6963, 6969, 6976, 6982, 6986, 7056
GROUND_LIMIT, CHECK_LIMIT = 35_000, 2_000_000
RB, LB, B, A = 65, 66, 64, 128


def module(name, path):
    spec = spec_from_file_location(name, path)
    result = module_from_spec(spec)
    spec.loader.exec_module(result)
    return result


lift = module("lift_box", EXPERIMENTS / "E441-four-two-west-lift-contact/lift_contacts.py")
physics = module("movement", EXPERIMENTS / "E108-eight-four-final-acceleration-bound/model.py")
stairs, io = lift.stairs, lift.helper


def motion(ram):
    fields = {k: ram[address] for k, address in physics.FIELDS.items()}
    return physics.position(fields), physics.key_for(fields)


def canonical(f):
    return LB if f == LAUNCH - 1 else RB


def choices(grounded):
    directions = physics.RAW_MASKS if grounded else (0, 1, 2, 3, 64, 65, 66, 67)
    return {physics.input_class(pad, grounded, grounded): pad for pad in reversed(directions)}


def rank(x16, path):
    edits = sum(pad != canonical(f) for f, pad in enumerate(path, FIRST + 1))
    return x16, -edits, tuple(-pad for pad in path)


def envelope(initial):
    counts, leaders, checks = [], {}, 0
    initial_x, state = initial
    current = {state: (initial_x, ())}
    ground, air = choices(True), choices(False)
    for frame in range(FIRST + 1, WEST + 1):
        following = {}
        for state, (x16, history) in current.items():
            if frame == LAUNCH and state[2] < 25:
                continue
            for action, pad in (ground if frame < LAUNCH else air).items():
                after = physics.step(state, *action)
                checks += 1
                if after[0] < 0:
                    continue
                end, path = x16 + after[0], (*history, pad)
                prior = following.get(after)
                if prior is None or end > prior[0] or (end == prior[0] and rank(end, path) > rank(*prior)):
                    following[after] = end, path
        assert len(following) <= GROUND_LIMIT and checks <= CHECK_LIMIT
        x16, path = max(following.values(), key=lambda row: rank(*row))
        leaders[frame] = dict(x16=x16, pads=path)
        counts.append(dict(frame=frame, distinct_motion=len(following), x16=x16))
        current = following
    return dict(model_updates=checks, columns=counts, selected={f: leaders[f] for f in (CEILING, BRIDGE, WEST - 1, WEST)})


def dry_paths(initial, pads):
    state = initial[1]
    result = {FIRST: initial}
    x16 = initial[0]
    for f, pad in pads.items():
        state = physics.step(state, *physics.input_class(pad, f < LAUNCH, f < LAUNCH))
        x16 += state[0]
        result[f] = x16, state
    return result


def schedules(initial, model):
    paths = {"a4-control": (4, {}),
             "a5-ceiling-pace": (5, dict(enumerate(model["selected"][CEILING]["pads"], FIRST + 1))),
             "a4-west-pace": (4, dict(enumerate(model["selected"][WEST - 1]["pads"], FIRST + 1)))}
    for label, (hold, changes) in paths.items():
        pads = {f: changes.get(f, canonical(f)) for f in range(FIRST + 1, LAST + 1)}
        if label != "a4-control" and sum(pads[f] != canonical(f) for f in pads if f <= CEILING) < 2:
            dry = dry_paths(initial, pads)
            eligible = [f for f in range(6975, 6980) if pads[f] == RB and dry[f - 1][1][0] == dry[f][1][0] == 40]
            assert len(eligible) >= 2
            for f in eligible[:2]:
                pads[f] = B
        yield label, {f: pad | (A if LAUNCH <= f < LAUNCH + hold else 0) for f, pad in pads.items()}


def controller_text(pad):
    return "".join(ch if pad & (1 << i) else "." for i, ch in enumerate("RLDUTSBA"))


def export(label, pads):
    frame = 0
    target = OUT / f"{label}.fm2"
    parts = SOURCE.read_text().splitlines(keepends=True)
    for idx, original in enumerate(parts):
        if not original.startswith("|"):
            continue
        frame += 1
        if frame in pads:
            row = original.split("|")
            row[2] = controller_text(pads[frame])
            parts[idx] = "|".join(row)
    text = "".join(parts)
    if target.exists():
        assert text == target.read_text()
    else:
        target.write_text(text)
    return target


def observe(f, ram):
    row = lift.observe(f, ram)
    if row["lift_box"] is not None:
        row["depth"] = row["player_box"][3] - row["lift_box"][1]
    column, height = 896 // 16 % 32, 144
    row["ceiling_tile"] = ram[(0x500 if column < 16 else 0x5D0) + column % 16 + height - 32]
    return row


def pin(movie, label):
    for suffix, driver in (("", "offscreen"), ("-retry", "minimal")):
        path = OUT / f"fceux-{label}{suffix}"
        record = path / "validation.json"
        if not path.exists():
            subprocess.run([sys.executable, "-B", str(io.VERIFY), "--movie", str(movie), "--out", str(path),
                            "--start", str(FIRST), "--end", str(LAST)], cwd=ROOT, stdout=sys.stderr,
                           env=dict(os.environ, QT_QPA_PLATFORM=driver, SDL_VIDEODRIVER="dummy"), check=False)
        if record.is_file() and io.load(record)["status"] == "complete":
            return stairs.pinned(path, movie, FIRST, LAST)
        trace = path / "trace.csv"
        if trace.exists() and trace.stat().st_size:
            raise RuntimeError(f"Incomplete FCEUX observations for {label}")
    raise RuntimeError(f"FCEUX did not finish {label}")


def summarize(rows):
    points = {f: observe(f, ram) for f, ram in rows.items()}
    outcome = lift.summarize(rows)
    return dict(move={f: points[f] for f in (6968, 6975, CEILING, BRIDGE, WEST - 1, WEST, WEST + 1, 7044, LAST)},
                stops=outcome["side"], first_shore=outcome["first_shore"], lift_support=outcome["top_range"])


def run():
    OUT.mkdir(parents=True, exist_ok=True)
    lift.LAST = LAST
    inherited, in_sha = stairs.pinned(ARCHIVE, SOURCE, FIRST, BRIDGE)
    initial = motion(inherited[FIRST])
    assert initial == (14028, (24, 140, 24, 3, 1, True, 0))
    calculation = envelope(initial)
    assert 3 * LAST <= 22_000
    archived = OLD / "trace.csv"
    arch_sha = io.digest(archived)
    assert io.load(OLD / "run.json")["outputs_sha256"][archived.name] == arch_sha
    known = stairs.trace(archived, FIRST, LAST, OLD_CASE)
    reports, snapshots = {}, {}
    for label, pads in schedules(initial, calculation):
        movie = export(label, pads)
        rows, trace_sha = pin(movie, label)
        snapshots[label] = rows
        assert rows[FIRST] == inherited[FIRST]
        dry = dry_paths(initial, pads)
        checks = sum(motion(rows[f]) == dry[f] for f in range(FIRST + 1, WEST))
        if label == "a4-control":
            assert rows == known and checks == WEST - FIRST - 1
            assert movie.read_bytes() == (OLD / "candidates" / f"{OLD_CASE}.fm2").read_bytes()
        result = summarize(rows)
        end, shore = result["move"][LAST], result["move"][7044]
        gain = (result["first_shore"] and end["live"] and end["raw"] == 40
                and ((end["gap"] >= 131 and shore["x16"] > 17164)
                     or (end["gap"] >= 132 and shore["x16"] >= 17066)))
        retained = None
        if gain:
            retained = HERE / "candidates" / movie.name
            retained.parent.mkdir(exist_ok=True)
            shutil.copyfile(movie, retained)
        reports[label] = dict(observations=result, matched_dry_prefix_samples=checks,
                              first_prep_pads=[pads[f] for f in range(FIRST + 1, CEILING + 1)],
                              movie_sha256=io.digest(movie), trace_sha256=trace_sha,
                              candidate=retained.name if retained else None)
    control, coast = (snapshots[label] for label in ("a4-control", "a4-west-pace"))
    carry = {}
    for f in (WEST, 6989, 7000):
        before, after = observe(f, control[f]), observe(f, coast[f])
        carry[f] = dict(control=before, changed=after, gain_x16=after["x16"] - before["x16"])
    reset_x16 = carry[WEST]["changed"]["x16"]
    latest = 7152
    optimistic_restart = reset_x16 + sum(min(40, 2 * update) for update in range(1, latest - WEST + 1))
    return dict(source_trace_sha256=in_sha, matched_e452_a4_trace_sha256=arch_sha,
                conditional_envelope=calculation, replays=reports, post_stop_phase=carry,
                single_stop_cap_projection_7152_x16=optimistic_restart)


if __name__ == "__main__":
    print(json.dumps(run(), indent=2, sort_keys=True))
