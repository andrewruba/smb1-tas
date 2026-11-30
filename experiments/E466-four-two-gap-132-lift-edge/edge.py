#!/usr/bin/env python3
"""Compare ordinary NES running releases and taps on the gap-132 bridge."""

import argparse
from importlib.util import module_from_spec, spec_from_file_location
import json
from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = ROOT / "local/experiments/E466"
E436 = "six-coasts-earlier-jump"
SOURCE = HERE.parent / f"E436-four-two-walking-cap-force/candidates/{E436}.fm2"
ARCHIVE = ROOT / f"local/experiments/E436/replay-001/{E436}"
FIRST, RELEASE, JUMP, CAP, BRIDGE, ARCHIVE_END, LAST = 6944, 6947, 6951, 6964, 6982, 7054, 7063
EDGE_TAPS = (6986, 6987, 6988)
STATE_LIMIT, TRANSITION_LIMIT = 100_000, 1_000_000
LEFT, A = 2, 128

spec = spec_from_file_location("window", HERE.parent / "E462-four-two-6969-lift-balance/balance.py")
window = module_from_spec(spec)
spec.loader.exec_module(window)
window.OUT, window.FIRST, window.LAST = OUT, FIRST, LAST
physics, lift, stairs = window.physics, window.lift, window.stairs


def dry(initial, pads):
    x16, old = initial
    states = {FIRST: initial}
    for f in range(FIRST + 1, CAP + 1):
        old = physics.step(old, *physics.input_class(pads[f], f <= JUMP, f < JUMP))
        x16 += old[0]
        states[f] = x16, old
    return states


def rank(entry):
    x16, changes = entry
    return x16, -len(changes), tuple((-f, -pad) for f, pad in changes)


def screen(source, control):
    initial = window.motion(control[FIRST])
    base = dry(initial, source)
    for f, state in base.items():
        assert state == window.motion(control[f]), f
        assert control[f][0x490] == 255
    assert base[CAP][1][0] == 40
    assert base[RELEASE][0] // 16 == 812
    choices = window.choices(True)
    frontier, draws, counts = {(initial[1], initial[0]): (initial[0], ())}, 0, {}
    for f in range(FIRST + 1, JUMP):
        following = {}
        for (state, _), (x16, edits) in frontier.items():
            for action, pad in choices.items():
                draws += 1
                after = physics.step(state, *action)
                x = x16 + after[0]
                if after[0] <= 0 or (f == RELEASE and x // 16 != 812):
                    continue
                if f == JUMP - 1 and after[2] < 25:
                    continue
                trial_edits = edits if pad == source[f] else (*edits, (f, pad))
                entry = x, trial_edits
                # Preserve smaller positions until the whole-pixel release constraint is applied.
                key = after, x if f < RELEASE else None
                old = following.get(key)
                if old is None or rank(old) < rank(entry):
                    following[key] = entry
        frontier = following
        counts[f] = len(frontier)
        assert len(frontier) <= STATE_LIMIT and draws <= TRANSITION_LIMIT

    def after_launch(state, entry):
        x16, edits = entry
        for f in range(JUMP, CAP + 1):
            state = physics.step(state, *physics.input_class(source[f], f == JUMP, False))
            x16 += state[0]
        return x16, edits, state[0]

    leaders = [after_launch(key, entry) for (key, _), entry in frontier.items()]
    x16, edits, cap_raw = max(leaders, key=lambda row: rank(row[:2]))
    release_pads = {RELEASE: source[RELEASE] | LEFT}
    combined = source | release_pads
    release = dry(initial, combined)
    measured = dict(dry_archive_updates=CAP - FIRST, initial_x16=initial[0],
                    initial_motion=initial[1], transitions=draws, states=counts,
                    model_best_cap_x16=x16, model_best_cap_speed=cap_raw,
                    model_best_cap_lead_sixteenths=x16 - base[CAP][0],
                    model_best_edits={f: window.controller_text(pad) for f, pad in edits},
                    extra_left_model_release=release[RELEASE],
                    extra_left_model_cap_lead_sixteenths=release[CAP][0] - base[CAP][0])
    variants = {"extra-left-on-release": release_pads}
    if x16 > base[CAP][0] and release_pads != dict(edits):
        variants["dry-leader"] = dict(edits)
    for f in EDGE_TAPS:
        variants[f"edge-tap-{f}"] = {f: source[f] | A} | {g: source[g] & ~A for g in range(7012, 7049)}
    return measured, variants


def export(label, edits, source):
    rows = SOURCE.read_bytes().splitlines(keepends=True)
    indices = [i for i, row in enumerate(rows) if row.startswith(b"|")]
    for f, pad in edits.items():
        idx = indices[f - 1]
        parts = rows[idx].split(b"|")
        assert lift.decode(parts[2].decode("ascii")) == source[f] != pad, f
        parts[2] = window.controller_text(pad).encode("ascii")
        rows[idx] = b"|".join(parts)
    target = OUT / f"{label}.fm2"
    content = b"".join(rows)
    if target.exists():
        assert target.read_bytes() == content
    else:
        target.write_bytes(content)
    return target


def observe(rows, ref):
    states = {f: lift.observe(f, ram) for f, ram in rows.items()}
    assert states[FIRST]["live"]
    top = [p for p in states.values() if p["live"] and p["active"] is not None and p["active"] == p["lift_flag"]]
    shore = next((p for p in states.values() if p["live"] and p["x16"] >= 996 * 16 and p["grounded"]
                  and p["y"] in (176, 192) and p["lift_flag"] in (0xFF, None)), None)
    side = [p["frame"] for p in states.values() if p["frame"] >= 6960 and p["side_timer"]]
    next_strip = next((p["frame"] for p in states.values()
                       if 6960 <= p["frame"] <= BRIDGE and p["grounded"] and p["y"] == 112), None)
    ref_end = lift.observe(ARCHIVE_END, ref[ARCHIVE_END])
    end = states[ARCHIVE_END]
    saved = {RELEASE, RELEASE + 1, JUMP, CAP, BRIDGE, 6988, 7012, 7022, 7023, 7026, 7044,
             ARCHIVE_END, max(states)}
    if top:
        saved.update((top[0]["frame"] - 1, top[0]["frame"], top[-1]["frame"]))
    if shore:
        saved.add(shore["frame"])
    gaps = [p["gap"] for p in states.values() if p["live"] and p["frame"] >= RELEASE]
    bridge_speeds = [p["raw"] for p in states.values() if p["frame"] >= BRIDGE]
    return dict(live_gap_range_from_release=[min(gaps), max(gaps)],
                raw_speed_range_from_bridge=[min(bridge_speeds), max(bridge_speeds)],
                outside_live_playfield=[p["frame"] for p in states.values() if not p["live"]],
                end_lead_sixteenths=end["x16"] - ref_end["x16"], second_strip=next_strip,
                lift_support=[top[0]["frame"], top[-1]["frame"]] if top else None,
                first_shore=shore["frame"] if shore else None, side_timer_frames=side,
                samples={f: states[f] for f in sorted(saved)})


def main(plan):
    OUT.mkdir(parents=True, exist_ok=True)
    control, trace_sha = stairs.pinned(ARCHIVE, SOURCE, FIRST, ARCHIVE_END)
    source = {f: lift.decode(pad) for f, pad in enumerate(stairs.movie_pads(SOURCE), 1)}
    assert all(control[f][0x6FC] == source[f] for f in range(FIRST, ARCHIVE_END + 1))
    bound, variants = screen(source, control)
    report = dict(source_movie_sha256=lift.helper.digest(SOURCE), source_trace_sha256=trace_sha,
                  frames=[FIRST, LAST], model=bound, control=observe(control, control), variants={})
    assert len(variants) <= 5
    for label, edits in variants.items():
        movie = export(label, edits, source)
        case = dict(movie_sha256=lift.helper.digest(movie),
                    edits={f: window.controller_text(pad) for f, pad in sorted(edits.items())})
        if not plan:
            result, sha = window.pin(movie, label)
            assert all(control[f] == result[f] for f in range(FIRST, min(edits)))
            assert all(result[f][0x6FC] == edits.get(f, source[f]) for f in result)
            case.update(trace_sha256=sha, **observe(result, control))
        report["variants"][label] = case
    return report


if __name__ == "__main__":
    argparser = argparse.ArgumentParser(description=__doc__)
    argparser.add_argument("--plan", action="store_true")
    args = argparser.parse_args()
    print(json.dumps(main(args.plan), indent=2))
