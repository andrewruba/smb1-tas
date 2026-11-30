#!/usr/bin/env python3
"""Measure the stock NES 4-2 pipe stop and vary the preceding jump."""

from collections import Counter
from importlib.util import module_from_spec, spec_from_file_location
from itertools import product
import json
from pathlib import Path
import shutil
import sys


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
PARENT = HERE.parent / "E512-four-two-faster-head-bump-takeoff"
PRIOR = ROOT / "local/experiments/E512"
OUT = ROOT / "local/experiments/E515"
FIRST, DEADLINE = 7142, 7160
MOUTH = 1348 * 16

sys.path.insert(0, str(PARENT))
from source import carry, correction_grant, old, window


def load_vertical():
    path = HERE.parent / "E146-four-two-warp-opening-jumps/opening.py"
    spec = spec_from_file_location("warp_jump_e146", path)
    module = module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def absolute_actor_x(row, index):
    return row[0x6e + index] * 256 + row[0x87 + index]


def clear(row):
    return all(
        not row[0x0f + i] or not 1300 <= absolute_actor_x(row, i) <= 1400
        for i in range(6)
    ) and row[0x3a1] == 0


def masked(row):
    return (row[0x57], row[0x490], row[0x785]) == (0, 0xfe, 16)


def stop(rows):
    return next(
        ((frame, row) for frame, row in rows.items()
         if FIRST <= frame <= DEADLINE and old.safe(row) and masked(row)
         and carry.x16(row) >= 1320 * 16), None
    )


def position_bound(frame, row):
    # With right masked and speed zero, movement can't carry east before
    # terrain. Grant one pixel from terrain, and all later free corrections.
    assert frame < DEADLINE and masked(row) and clear(row)
    x = carry.x16(row)
    previous_end = x + correction_grant(0, DEADLINE - frame)
    masked_end = x + 16 + correction_grant(0, DEADLINE - frame - 1)
    return dict(frame=frame, x16=x, y=row[0xce], old_end_x16=previous_end,
                end_x16=masked_end, shortfall_x16=MOUTH-masked_end)


def pins():
    report = carry.load(PARENT / "source-evidence.json")["source"]
    configs = {
        "safe_source": ("faster-gap123-source", report["pinned"]["safe_source"]),
        "stop": ("faster-gap123-source-stop", report["pinned"]["stop"]),
        "two_east": ("faster-gap123-two-east", report["earlier_deep_foot"]["pinned_east"]),
    }
    controls = {}
    for label, (name, proof) in configs.items():
        movie = PARENT / "candidates" / f"{name}.fm2"
        rows, sha = carry.pin_samples(movie, PRIOR / f"fceux-{name}")
        assert (sha, carry.digest(movie)) == (proof["trace_sha256"], proof["movie_sha256"])
        controls[label] = rows
    two_east = controls["two_east"]
    assert [(carry.x16(two_east[f]), two_east[f][0xce], two_east[f][0x490])
            for f in range(7145, 7149)] == [
        (21329, 133, 254), (21344, 137, 253), (21360, 141, 253), (21346, 144, 254)
    ]
    return controls, report


def archive(report):
    vine = PARENT / "candidates/faster-gap123-vine.fm2"
    carry.OUT = PRIOR
    config = carry.load(PRIOR / "tall.json")
    data, receipt = carry.batch("tall", vine, config, False)
    expected = report["tall"]
    assert {k: receipt[k] for k in expected} == expected
    return data, receipt


def existing_bounds(data, controls):
    stops = {}
    for name, rows in data.items():
        found = stop(rows)
        if name != "baseline" and found and all(
            clear(row) for frame, row in rows.items() if FIRST <= frame <= DEADLINE and old.safe(row)
        ):
            frame, row = found
            record = position_bound(frame, row)
            stops[(frame, record["x16"], record["y"])] = record
    actual = {}
    for key in ("stop", "two_east"):
        frame, row = stop(controls[key])
        assert (frame, carry.x16(row), row[0xce]) in stops
        actual[key] = position_bound(frame, row)
    assert stops and all(row["shortfall_x16"] > 0 for row in stops.values())
    return dict(archive_stops=list(stops.values()), pinned=actual)


def vertical_check(controls):
    physics = load_vertical()
    support = controls["two_east"][7148]
    assert (support[0xce], support[0x1d], support[0x9f]) == (144, 0, 0)

    def arc(cache, hold):
        phase = (144, *physics.leap(cache)[1:])
        for update in range(1, 65):
            phase = physics.fall(phase, update <= hold)
            yield update, phase
            if phase[0] >= 128 and phase[1] >= 0:
                break

    jumps = {}
    for raw_cache in (0, 16, 25):
        known = []
        for hold in range(1, 33):
            flight = list(arc(raw_cache, hold))
            last, state = flight[-1]
            assert last < 64
            known.append((last, hold, state[0], min(phase[0] for _, phase in flight)))
        jumps[raw_cache] = dict(zip(("updates", "hold", "return_y", "minimum_y"), min(known)))

    stage = PRIOR / "earlier-interior-rehop"
    receipt = carry.load(stage / "run.json")
    trace_path = stage / "trace.csv"
    name = "jump7149-a1-r"
    movie = stage / "candidates" / f"{name}.fm2"
    assert carry.digest(movie) == receipt["candidate_sha256"][movie.name]
    assert carry.digest(trace_path) == receipt["outputs_sha256"][trace_path.name]
    actual = {f: row for trial, f, row in carry.observed(stage) if trial == name and f >= 7148}
    assert actual[7148] == support
    window.OUT, window.FIRST, window.LAST = OUT, 7148, max(actual)
    pinned, sha = window.pin(movie, "y144-short-jump")
    assert actual == pinned
    checks = 0
    for update, phase in arc(support[0x700], 1):
        f = 7148 + update
        if f not in actual:
            break
        row = actual[f]
        assert (row[0xce], carry.signed(row[0x9f]), row[0x433], row[0x416],
                row[0x709], row[0x70a], row[0x1d]) == phase, f
        checks += 1
    return dict(earliest_free_return=jumps, actual_profile=dict(
        movie_sha256=carry.digest(movie), trace_sha256=sha, checked_updates=checks,
        cached_speed=support[0x700], deadline=carry.pose(DEADLINE, pinned[DEADLINE])
    ))


def try_supports(data, archived, report):
    total, trials, stops, latest = 0, 0, Counter(), {}
    feet, closest, results = [], None, []
    carry.OUT = OUT
    for f in report["support_dates"][-3:]:
        label = next(n for n in data if n.endswith(f"-t{f+1}-a16"))
        parent = PRIOR / "tall/candidates" / f"{label}.fm2"
        assert carry.digest(parent) == archived["candidates"][parent.name]
        row = data[label][f]
        assert old.safe(row) and (row[0xce], row[0x1d], row[0x57]) == (112, 0, 40)
        assert not row[0x6fc] & 128
        histories = [(f"j{f+delay}-a{hold:02}", carry.route(f, DEADLINE, [(f+delay, hold)]))
                     for delay, hold in product(range(1, 4), range(1, 33))]
        job = carry.job_for(parent, f, DEADLINE, histories, ((f, f+3), (FIRST, DEADLINE)))
        assert total + job["limits"]["max_emulated_frames"] <= 46_000
        traces, receipt = carry.batch(f"support-{f}", parent, job, True)
        control = traces.pop("baseline")
        assert all(data[label][frame] == sample for frame, sample in control.items())
        total += receipt["advances"]
        trials += receipt["trials"]
        stops_here = Counter()
        for name, samples in traces.items():
            assert samples[f] == row
            if any(old.source_plant(sample) for sample in samples.values()):
                continue
            for g, sample in samples.items():
                if g < FIRST or not old.safe(sample) or (sample[0xce], sample[0x1d]) != (128, 0):
                    continue
                score = carry.x16(sample), -g
                if closest is None or score > closest[0]:
                    closest = score, name, carry.pose(g, sample)
                if score[0] >= MOUTH:
                    feet.append((f, name, g))
            head = stop(samples)
            if head is None or not clear(head[1]):
                continue
            g, sample = head
            bound = position_bound(g, sample)
            stops_here[g] += 1
            rank = g, carry.x16(sample), -sample[0xce]
            if not latest or rank > latest["rank"]:
                latest = dict(rank=rank, trial=name, bound=bound, batch=receipt["batch"],
                              candidate_sha256=receipt["candidates"][f"{name}.fm2"],
                              state=carry.pose(g, sample), samples=samples)
        stops.update(stops_here)
        results.append(dict(support=carry.pose(f, row), parent=label, stops=dict(sorted(stops_here.items())),
                            receipt={k: v for k, v in receipt.items() if k != "candidates"}))
    assert trials <= 288 and total <= 46_000
    if feet:
        (OUT / "mouths.json").write_text(json.dumps(feet, indent=2))
        raise RuntimeError("An actual 47/0 mouth qualifies for Down playback")
    if latest and latest["bound"]["frame"] > 7145:
        keep_later_stop(latest)
    if latest:
        latest.pop("samples")
    return dict(trials=trials, advances=total, first_stops=dict(sorted(stops.items())),
                best_shallow=closest[2] | {"trial": closest[1]} if closest else None,
                latest_stop=latest, support_trials=results)


def keep_later_stop(latest):
    source = OUT / latest["batch"] / "candidates" / (latest["trial"] + ".fm2")
    assert carry.digest(source) == latest["candidate_sha256"]
    samples = latest["samples"]
    window.OUT, window.FIRST, window.LAST = OUT, FIRST, DEADLINE
    pinned, sha = window.pin(source, "later-first-stop")
    assert pinned == {f: row for f, row in samples.items() if f >= FIRST}
    target = HERE / "candidates/later-first-stop.fm2"
    target.parent.mkdir(exist_ok=True)
    shutil.copyfile(source, target)
    latest["pinned"] = dict(samples=len(pinned), trace_sha256=sha, file=str(target.relative_to(HERE)))


def observe_return(control):
    first, end = 7148, 7172
    movie = PARENT / "candidates/faster-gap123-two-east.fm2"
    pads = dict(right=carry.RIGHT, left=carry.BRAKE, both=carry.BOTH, coast=carry.NEUTRAL)
    histories = []
    for (name, pad), hold in product(pads.items(), range(1, 7)):
        route = list(carry.route(first, end, [(first+1, hold)]))
        route[0] = pad[:-1] + "A"
        histories.append((f"{name}-a{hold}", tuple(route)))
    carry.OUT = OUT
    job = carry.job_for(movie, first, end, histories, ((first, end),))
    assert job["limits"]["max_emulated_frames"] <= 7_900
    data, receipt = carry.batch("interior-return", movie, job, True)
    baseline = data.pop("baseline")
    assert all(baseline[f] == control[f] for f in baseline.keys() & control.keys())
    feet = []
    for label, samples in data.items():
        assert samples[first] == control[first]
        for f, row in samples.items():
            if old.safe(row) and (row[0xce], row[0x1d]) == (128, 0):
                feet.append((f, carry.x16(row), label))
    report = dict(receipt={k: v for k, v in receipt.items() if k != "candidates"},
                  histories_with_foot=len({label for _, _, label in feet}))
    if not feet:
        return report | {"earliest_foot": None, "farthest_foot": None}
    when, _, label = min(feet, key=lambda item: (item[0], -item[1], item[2]))
    last, _, farthest = max(feet, key=lambda item: (item[1], -item[0], item[2]))
    replay = OUT / receipt["batch"] / "candidates" / f"{label}.fm2"
    assert carry.digest(replay) == receipt["candidates"][replay.name]
    window.OUT, window.FIRST, window.LAST = OUT, first, end
    pinned, sha = window.pin(replay, "interior-return")
    assert pinned == data[label]
    target = HERE / "candidates/late-shallow-return.fm2"
    target.parent.mkdir(exist_ok=True)
    shutil.copyfile(replay, target)
    return report | dict(
        earliest_foot=carry.pose(when, pinned[when]) | {"trial": label},
        farthest_foot=carry.pose(last, data[farthest][last]) | {"trial": farthest},
        replay=dict(movie_sha256=carry.digest(target), trace_sha256=sha, samples=len(pinned),
                    file=str(target.relative_to(HERE))),
    )


def run():
    controls, report = pins()
    data, receipt = archive(report)
    return dict(existing=existing_bounds(data, controls), vertical=vertical_check(controls),
                native=try_supports(data, receipt, report), return_past_deadline=observe_return(controls["two_east"]))


if __name__ == "__main__":
    print(json.dumps(run(), indent=2))
