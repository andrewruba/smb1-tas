#!/usr/bin/env python3
"""Measure original NES 4-2 running-jump preparations at camera gap 133."""

from functools import cache
from importlib.util import module_from_spec, spec_from_file_location
import json
from pathlib import Path
import shutil


HERE = Path(__file__).resolve().parent
OUT = HERE.parents[1] / "local/experiments/E479"
SOURCE = HERE.parent / "E474-four-two-walking-crest-force/candidates/gap-133-shore.fm2"
ARCHIVE = OUT.parent / "E474/fceux-late-recover-shore"
APPROACH, CREST, FIRST, RELEASE, CAP, BRIDGE, LAST = 6887, 6910, 6944, 6948, 6964, 6982, 7054
EARLY, LATE, EDGE_TAPS = 6949, 6954, (6987, 6988, 6989)
R, B, A = 1, 64, 128

spec = spec_from_file_location("e479_window", HERE.parent / "E462-four-two-6969-lift-balance/balance.py")
window = module_from_spec(spec)
spec.loader.exec_module(window)
physics, lift, stairs = window.physics, window.lift, window.stairs
window.FIRST, window.LAST, window.OUT = FIRST, LAST, OUT
lift.LAST, lift.OUT = LAST, OUT


def horizontal(x, motion, pad, grounded, jump=False):
    advanced = physics.step(motion, *physics.input_class(pad, grounded, grounded and not jump))
    return x + advanced[0], advanced


def authenticate(stock):
    rows, sha = stairs.pinned(ARCHIVE, SOURCE, CREST, LAST)
    start = lift.observe(FIRST, rows[FIRST])
    held = lift.observe(RELEASE, rows[RELEASE])
    assert (start["x16"], start["y"], start["raw"], start["camera"], start["side_timer"]) == (12925, 112, 18, 680, 5)
    assert (held["x16"], held["y"], held["raw"], held["gap"], held["side_timer"]) == (13015, 112, 25, 133, 1)
    current = window.motion(rows[FIRST])
    for f in range(FIRST + 1, CAP + 1):
        assert rows[f][0x490] == rows[f - 1][0x490] == 255
        pad = stock[f]
        assert pad == rows[f][0x6FC]
        current = horizontal(*current, pad, rows[f - 1][0x1D] == 0, f == 6951)
        assert current == window.motion(rows[f]), f
    assert current[1][0] == 40
    return rows, dict(movie_sha256=lift.helper.digest(SOURCE), trace_sha256=sha, matched_updates=CAP - FIRST)


def project(initial, stock):
    moves = 0

    @cache
    def airborne(motion, f):
        nonlocal moves
        if f > CAP:
            return 0, motion[0]
        after = physics.step(motion, *physics.input_class(R | B, False, False))
        moves += 1
        travel, speed = airborne(after, f + 1)
        return after[0] + travel, speed

    def sort_key(row):
        x, _, path = row
        return -x, sum(pad != stock[f] for f, pad in enumerate(path, FIRST + 1)), path

    floor = window.choices(True)
    launch_pads = [pad | A for pad in window.choices(False).values()]
    x0, starting_motion = initial
    states = {(x0, starting_motion): ()}
    sizes, leaders, selected = {}, {}, {}
    for f in range(FIRST + 1, LATE + 1):
        if f >= EARLY:
            classes = {}
            for (x, motion), inputs in states.items():
                if motion[2] < 25:
                    continue
                height = 28 if motion[2] >= 28 else 25
                for pad in launch_pads:
                    xj, airborne_motion = horizontal(x, motion, pad, True, True)
                    moves += 1
                    travel, speed = airborne(airborne_motion, f + 1)
                    entry = xj + travel, speed, inputs + (pad,)
                    winner = classes.get(height)
                    if winner is None or sort_key(entry) < sort_key(winner):
                        classes[height] = entry
            leaders[f] = {height: {"x16": x, "raw": speed, "pads": pads}
                          for height, (x, speed, pads) in sorted(classes.items())}
            for height, entry in sorted(classes.items()):
                selected[f"hop{f}-class{height}"] = entry
        if f == LATE:
            break

        following = {}
        for (x, motion), path in states.items():
            for action, pad in floor.items():
                after = physics.step(motion, *action)
                moves += 1
                x1 = x + after[0]
                if after[0] <= 0 or (f == RELEASE and x1 < 813 * 16):
                    continue
                earlier = following.get((x1, after))
                changed = path + (pad,)
                if earlier is None or sort_key((x1, after[0], changed)) < sort_key((x1, after[0], earlier)):
                    following[x1, after] = changed
        states = following
        sizes[f] = len(states)
        assert len(states) <= 100_000 and moves <= 1_000_000
    assert moves <= 1_000_000
    return selected, dict(evaluated_updates=moves, floor_states=sizes, date_leaders=leaders)


def schedules(stock, selected):
    edits = {}
    for label, (_, _, pads) in selected.items():
        launch = FIRST + len(pads)
        assert EARLY <= launch <= LATE
        setup = dict(enumerate(pads, FIRST + 1))
        setup.update(dict.fromkeys(range(launch + 1, CAP + 1), R | B))
        for edge in EDGE_TAPS:
            changed = setup | {f: stock[f] & ~A for f in EDGE_TAPS} | {edge: stock[edge] | A}
            changed = {f: pad for f, pad in sorted(changed.items()) if pad != stock[f]}
            if changed and changed not in edits.values():
                edits[f"{label}-edge{edge}"] = changed
    return edits


def brief(rows):
    observed = lift.summarize(rows)
    bridge = lift.observe(BRIDGE, rows[BRIDGE])
    released = lift.observe(RELEASE, rows[RELEASE])
    shore, end = observed["first_shore"], observed["end"]
    points = [lift.observe(f, rows[f]) for f in range(RELEASE, LAST + 1)]
    second = next((p for p in points if p["frame"] >= CAP and p["live"] and p["grounded"] and p["y"] == 112), None)
    gap = min((p["gap"] for p in points if p["live"]), default=None)
    cap_x16, motion = window.motion(rows[CAP])
    result = dict(held=tuple(released[k] for k in ("x16", "raw", "camera", "gap")),
                  fixed_frame=(cap_x16, motion[0]), minimum_live_gap=gap,
                  bridge=tuple(bridge[k] for k in ("x16", "raw", "gap", "y")),
                  second_strip=second["frame"] if second else None,
                  first_shore=shore["frame"] if shore else None, lift_support=observed["top_range"],
                  end=tuple(end[k] for k in ("x16", "raw", "gap", "y", "grounded", "live")),
                  cap_projection_7152_x16=observed["cap_projection_x16"])
    if min(rows) <= CREST:
        keys = ("x16", "raw", "camera", "force", "side_timer")
        checkpoints = {f: lift.observe(f, rows[f]) for f in (CREST, 6924, 6925, 6932, 6933, FIRST, RELEASE)}
        result["early_samples"] = {f: tuple(point[k] for k in keys) for f, point in checkpoints.items()}
    return result


def check(label, first, plans, original, expected, budget):
    assert first + (len(plans) + 2) * (LAST - first) <= budget
    trials = [stairs.edited_trial(name, edits, original) for name, edits in plans.items()]
    grouped, receipt = lift.replay(label, SOURCE, first, trials, expected)
    control = brief(grouped.pop("baseline"))
    return control, grouped, receipt


def earlier_phases(original, baseline, phases):
    designs = {f"b-only-{f}": {f: B} for f in range(APPROACH + 1, 6900)}
    control, results, receipt = check("earlier-phase", APPROACH, designs, original, baseline, 9_300)
    x, motion = window.motion(baseline[CREST])
    first_y = baseline[CREST][0xCE]

    def alternate_phase(ram):
        new_x, new_motion = window.motion(ram)
        return (new_x == x and new_motion[0] == motion[0] and new_motion[3:5] == motion[3:5]
                and ram[0xCE] == first_y and (new_motion[1] - motion[1]) % 32 != 0)

    seed = next((name for name, rows in results.items() if alternate_phase(rows[CREST])), None)
    combinations, combined, combined_receipt = {}, {}, None
    if seed:
        combinations = {f"{seed}-{name}": designs[seed] | edits for name, edits in phases.items()}
        compound_control, combined, combined_receipt = check("earlier-phase-with-crest", APPROACH, combinations,
                                                              original, baseline, 8_500)
        assert compound_control == control
    diagnostics = {}
    for name, edits in designs.items():
        f = next(iter(edits))
        rows = results[name]
        p, c = window.motion(rows[f - 1]), window.motion(rows[f])
        diagnostics[name] = dict(previous_state=p, changed_state=c, state_on_6910=window.motion(rows[CREST]),
                                 before_grounded=rows[f - 1][0x1D] == 0)
    proof = dict(control=control, single_receipt=receipt, phase_seed=seed, paired_receipt=combined_receipt,
                 diagnostics=diagnostics)
    return results, combined, designs | combinations, proof


def verify_gain(group, name, trace, edits):
    movie = lift.movie_for(group, name)
    frame = 0
    for old, new in zip(SOURCE.read_bytes().splitlines(), movie.read_bytes().splitlines(), strict=True):
        if not old.startswith(b"|"):
            assert old == new
            continue
        frame += 1
        before, after = old.split(b"|"), new.split(b"|")
        assert before[:2] == after[:2] and before[3:] == after[3:]
        expected = window.controller_text(edits[frame]).encode() if frame in edits else before[2]
        assert after[2] == expected

    window.FIRST = min(trace)
    copy = OUT / "gain.fm2"
    shutil.copyfile(movie, copy)
    pinned, sha = window.pin(copy, "gain")
    assert pinned == trace
    candidate = HERE / "candidates/faster-gap-133-shore.fm2"
    candidate.parent.mkdir(exist_ok=True)
    shutil.copyfile(movie, candidate)

    control = stairs.trace(OUT / group / "trace.csv", min(trace), LAST, "baseline")
    frames = tuple(f for f in (6888, 6901, 6910, 6918, 6924, 6933, RELEASE, 6957, 6958, 6959, BRIDGE, 7024, LAST)
                   if f in trace)
    fields = ("x16", "raw", "force", "gap", "side_timer")

    def sample(rows, f):
        row = lift.observe(f, rows[f])
        return [row[key] for key in fields]

    gain = {f: window.motion(trace[f])[0] - window.motion(control[f])[0] for f in trace}
    first_ahead = next((f for f, difference in gain.items() if difference > 0), None)
    return dict(name=name, edits=edits, movie_sha256=lift.helper.digest(candidate), trace_sha256=sha,
                matching_samples=len(pinned), candidate=candidate.relative_to(HERE).as_posix(), first_ahead=first_ahead,
                ticks_from_first_ahead=[min(gain[f] for f in gain if f >= first_ahead), max(gain[f] for f in gain if f >= first_ahead)]
                if first_ahead is not None else None,
                fields=fields, comparison={f: [sample(control, f), sample(pinned, f)] for f in frames})


def run():
    OUT.mkdir(parents=True, exist_ok=True)
    original = stairs.movie_pads(SOURCE)
    stock = {f: lift.decode(original[f - 1]) for f in range(APPROACH + 1, LAST + 1)}
    baseline, proof = authenticate(stock)
    leaders, model = project(window.motion(baseline[FIRST]), stock)
    plans = schedules(stock, leaders)
    assert len(plans) <= 36
    expected = {f: baseline[f] for f in range(FIRST, LAST + 1)}
    control, result, native = check("ground-and-hop-complete", FIRST, plans, original, expected, 12_000)
    results = {name: brief(rows) for name, rows in result.items()}
    assert all(row["fixed_frame"] == leaders[name.rsplit("-", 1)[0]][:2] for name, row in results.items())

    phases = {f"crest-{n}": {f: stock[f] & ~R for f in range(6919 - n, 6919)} for n in range(1, 8)}
    phase_control, phase_result, phase_receipt = check("later-crest-phase", CREST, phases, original, baseline, 8_500)
    phase_scores = {name: brief(rows) for name, rows in phase_result.items()}
    singles, paired, early_plans, early_receipt = earlier_phases(original, baseline, phases)
    early_scores = {name: brief(rows) for name, rows in (singles | paired).items()}

    def useful(row):
        x, speed, gap, _, grounded, live = row["end"]
        if not (speed == 40 and grounded and live and gap >= 133 and row["minimum_live_gap"] >= 133 and row["first_shore"]):
            return False
        return x > control["end"][0] or (x == control["end"][0] and row["first_shore"] < control["first_shore"])

    scores, all_edits = results | phase_scores | early_scores, plans | phases | early_plans
    name = max((name for name, row in scores.items() if useful(row)),
               key=lambda name: (scores[name]["end"][0], -scores[name]["first_shore"], -len(all_edits[name])), default=None)
    pin = None
    if name:
        group = next(label for runs, label in ((result, "ground-and-hop-complete"), (phase_result, "later-crest-phase"),
                                               (singles, "earlier-phase"), (paired, "earlier-phase-with-crest")) if name in runs)
        trace = (result | phase_result | singles | paired)[name]
        pin = verify_gain(group, name, trace, all_edits[name])
    return dict(control=control, archive=proof, calculation=model, native=native, results=results,
                phase_control=phase_control, phase_receipt=phase_receipt, phase_results=phase_scores,
                earlier=early_receipt | {"results": early_scores}, pin=pin)


if __name__ == "__main__":
    print(json.dumps(run(), indent=2))
