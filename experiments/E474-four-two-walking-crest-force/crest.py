#!/usr/bin/env python3
"""Measure capped coast phases on an original NES SMB1 walking crest."""

from importlib.util import module_from_spec, spec_from_file_location
from itertools import product
import json
import os
from pathlib import Path
import subprocess
import sys


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = ROOT / "local/experiments/E474"
E183 = HERE.parent / "E183-four-two-early-upper-side/candidates/extended-walking-hold.fm2"
E436 = HERE.parent / "E436-four-two-walking-cap-force/candidates/six-coasts-earlier-jump.fm2"
SOURCE = HERE.parent / "E466-four-two-gap-132-lift-edge/candidates/edge-tap-6987.fm2"
FIRST, CREST, STOP, REVERSE, RECOVERY, RELEASE, BRIDGE, LAST = (
    6910, 6918, 6924, 6925, 6933, 6947, 6982, 7054
)
R, L, B, A = 1, 2, 64, 128

spec = spec_from_file_location(
    "window", HERE.parent / "E462-four-two-6969-lift-balance/balance.py"
)
window = module_from_spec(spec)
spec.loader.exec_module(window)
window.OUT, window.FIRST, window.LAST = OUT, FIRST, LAST
lift, stairs = window.lift, window.stairs
physics = window.physics


def archives():
    intervals = {
        "E183": (E183, "fceux-deep-001", FIRST, CREST),
        "E436": (E436, "replay-001/six-coasts-earlier-jump", CREST + 1, 6986),
        "E466": (SOURCE, "fceux-edge-tap-6987", 6944, LAST),
    }
    verified, digests = {}, {}
    for id_, (movie, label, start, end) in intervals.items():
        rows, sha = stairs.pinned(OUT.parent / id_ / label, movie, start, end)
        overlap = set(rows) & set(verified)
        assert all(rows[f] == verified[f] for f in overlap)
        verified.update(rows)
        digests[id_] = dict(trace_sha256=sha, observations=len(rows))
    assert sorted(verified) == list(range(FIRST, LAST + 1))
    return verified, digests


def cases(source):
    yield "unchanged", {}
    for n in range(1, 8):
        yield f"coast-{n}", {f: source[f] & ~R for f in range(CREST - n + 1, CREST + 1)}
    for n in (0, 1):
        earlier = {RECOVERY - 1: B | R}
        later = {RECOVERY: B}
        coast = {CREST: source[CREST] & ~R} if n else {}
        for date, change in ((6932, earlier), (6934, later)):
            yield f"coast-{n}-recover-{date}", coast | change
    later = {RECOVERY: B}
    facing = {6947: R | L | B}
    delayed = {6950: R | B, 6951: L | B, 6952: R | B | A}
    yield "late-recover-facing", later | facing
    yield "late-recover-late-hop", later | delayed
    yield "late-recover-both", later | facing | delayed
    yield "late-recover-shore", later | facing | {6987: R | B, 6988: R | B | A}


def export(label, edits, source):
    if not edits:
        return SOURCE
    lines = SOURCE.read_bytes().splitlines(keepends=True)
    input_lines = [i for i, row in enumerate(lines) if row.startswith(b"|")]
    for f, pad in edits.items():
        index = input_lines[f - 1]
        parts = lines[index].split(b"|")
        assert lift.decode(parts[2].decode("ascii")) == source[f] != pad
        parts[2] = window.controller_text(pad).encode("ascii")
        lines[index] = b"|".join(parts)
    path = OUT / f"{label}.fm2"
    content = b"".join(lines)
    if path.exists():
        assert path.read_bytes() == content
    else:
        path.write_bytes(content)
    return path


def pin(movie, label):
    if label != "coast-0-recover-6934":
        return window.pin(movie, label)
    fresh = OUT / "fceux-late-fresh"
    if not fresh.exists():
        try:
            return window.pin(movie, label)
        except RuntimeError:
            for suffix in ("", "-retry"):
                old = OUT / f"fceux-{label}{suffix}" / "trace.csv"
                if old.exists() and old.stat().st_size:
                    raise
            short = OUT / "late.fm2"
            short.write_bytes(movie.read_bytes())
            subprocess.run([sys.executable, "-B", str(window.io.VERIFY), "--movie", str(short),
                            "--out", str(fresh), "--start", str(FIRST), "--end", str(LAST)],
                           cwd=ROOT, stdout=sys.stderr, check=True,
                           env=dict(os.environ, QT_QPA_PLATFORM="offscreen", SDL_VIDEODRIVER="dummy"))
    return stairs.pinned(fresh, movie, FIRST, LAST)


def observations(rows, control):
    samples = {f: lift.observe(f, ram) for f, ram in rows.items()}
    stop = samples[STOP]
    late_refresh = [f for f in range(REVERSE, RELEASE + 1) if samples[f]["side_timer"] == 16]
    first_floor = next((f for f in range(6940, 6950) if samples[f]["grounded"] and samples[f]["y"] == 112), None)
    second_floor = next((f for f in range(6956, BRIDGE + 1) if samples[f]["grounded"] and samples[f]["y"] == 112), None)
    shore = next((f for f in range(BRIDGE + 1, LAST + 1) if samples[f]["live"]
                  and samples[f]["x16"] >= 996 * 16 and samples[f]["grounded"]
                  and samples[f]["y"] == 176), None)
    marks = {FIRST, CREST, STOP, REVERSE, 6932, RECOVERY, RELEASE - 1, RELEASE, 6948, 6950, 6951, 6952,
             BRIDGE, 6986, 7023, 7024, 7044, LAST}
    marks.update(f for f in (first_floor, second_floor, shore) if f is not None)
    fields = ("x16", "y", "camera", "gap", "raw", "cache", "force", "side_timer", "sides", "grounded", "live")
    first_cap = next((f for f in range(6951, LAST + 1) if samples[f]["raw"] == 40 and samples[f]["live"]), None)
    bridge_gaps = [p["gap"] for f, p in samples.items() if BRIDGE <= f <= LAST and p["live"]]
    return dict(
        first_stop=[stop["x16"], stop["y"], stop["camera"], stop["raw"], stop["force"]],
        last_refresh=late_refresh[-1] if late_refresh else None,
        first_strip_support=first_floor, second_strip_support=second_floor, shore_support=shore,
        first_running_cap=first_cap,
        live_gap_from_bridge=[min(bridge_gaps), max(bridge_gaps)] if bridge_gaps else None,
        bridge_lead_sixteenths=samples[BRIDGE]["x16"] - lift.observe(BRIDGE, control[BRIDGE])["x16"],
        end_lead_sixteenths=samples[LAST]["x16"] - lift.observe(LAST, control[LAST])["x16"],
        samples={f: [samples[f][field] for field in fields] for f in sorted(marks)},
        sample_fields=fields,
    )


def early_release_bound(rows):
    x16, initial = window.motion(rows[6944])
    for f in (6944, 6945, 6946):
        p = lift.observe(f, rows[f])
        assert p["grounded"] and p["y"] == 112 and p["sides"] == 255
    for f in (6945, 6946):
        x, motion = window.motion(rows[f - 1])
        actual = physics.step(motion, *physics.input_class(rows[f][0x6FC], True, True))
        assert window.motion(rows[f]) == (x + actual[0], actual)
    choices = window.choices(True)
    assert len(choices) ** 2 <= 512
    furthest = x16
    for first, second in product(choices, repeat=2):
        after = physics.step(initial, *first)
        final = physics.step(after, *second)
        furthest = max(furthest, x16 + after[0] + final[0])
    return dict(start_x16=x16, pairs=len(choices) ** 2, maximum_x16=furthest,
                deficit_sixteenths=812 * 16 - furthest)


def run():
    OUT.mkdir(parents=True, exist_ok=True)
    control, receipts = archives()
    source = {f: lift.decode(pad) for f, pad in enumerate(stairs.movie_pads(SOURCE), 1)}
    assert all(control[f][0x6FC] == source[f] for f in control)
    for f in range(FIRST, CREST + 1):
        p = lift.observe(f, control[f])
        assert (p["raw"], p["cache"], control[f][0x33], control[f][0x45], p["pad"]) == (24, 24, 3, 1, 193)
    reports = {}
    facing_rows = None
    schedules = list(cases(source))
    assert len(schedules) == 16
    for label, edits in schedules:
        movie = export(label, edits, source)
        rows, sha = pin(movie, label)
        assert all(rows[f] == control[f] for f in range(FIRST, min(edits, default=LAST + 1)))
        for f, ram in rows.items():
            if lift.observe(f, ram)["live"]:
                assert ram[0x6FC] == edits.get(f, source[f])
        report = observations(rows, control)
        if "recover" not in label:
            n = len(edits)
            assert report["first_stop"] == [12671, 53, 680, 0, (128 - 416 * n) % 256]
            assert all(lift.observe(f, rows[f])["x16"] == lift.observe(f, control[f])["x16"]
                       for f in range(FIRST, STOP + 1))
        elif label.endswith("6932"):
            report["early_release_bound"] = early_release_bound(rows)
        if label == "late-recover-facing":
            facing_rows = rows
        elif label == "late-recover-shore":
            assert facing_rows is not None
            assert all(rows[f] == facing_rows[f] for f in range(FIRST, 6987))
        reports[label] = dict(movie_sha256=lift.helper.digest(movie), trace_sha256=sha, **report)
    return dict(archives=receipts, cases=reports)


if __name__ == "__main__":
    print(json.dumps(run(), indent=2))
