#!/usr/bin/env python3
"""Carry the earlier NES lift support through three established input movies."""

import json

from height import E441, FAST, FAST_PIN, OUT, ROOT, lift, pin, stairs


EXPERIMENTS = E441.parent
FIRST, CHANGED = 6968, 6975
SOURCES = {
    "shore-phase": (FAST, FAST_PIN, 7056),
    "vine-phase": (EXPERIMENTS / "E447-four-two-vine-source-composition/candidates/vine-source-approach.fm2",
                   ROOT / "local/experiments/E447/fceux-room", 7163),
    "boundary-phase": (EXPERIMENTS / "E450-four-two-plant-free-source-camera-hold/candidates/boundary-sixteenth.fm2",
                       ROOT / "local/experiments/E450/fceux-boundary", 7163),
}


def change(source, candidate):
    frame = 0
    changes = []
    for before, after in zip(source.read_text().splitlines(), candidate.read_text().splitlines(), strict=True):
        if not before.startswith("|"):
            assert before == after
            continue
        frame += 1
        old, new = before.split("|"), after.split("|")
        assert old[:2] == new[:2] and old[3:] == new[3:]
        if old[2] != new[2]:
            assert old[2] == "R.....BA" and new[2] == "R.....B."
            changes.append(frame)
    assert changes == [CHANGED]


def observe(f, ram):
    return dict(lift.observe(f, ram), engine=ram[0x0E], pointer=ram[0x750], entrance=ram[0x751],
                scroll=lift.signed(ram[0x6FF]), enemy_offset=ram[0x739], vine=ram[0x398],
                source_plant=any(ram[0x0F + i] and ram[0x16 + i] == 13
                                 and ram[0x6E + i] * 256 + ram[0x87 + i] == 1352 for i in range(6)))


def summary(frames):
    points = {f: observe(f, ram) for f, ram in frames.items()}
    support = next((row for row in points.values() if row["live"] and row["active"] is not None
                    and row["lift_flag"] == row["active"]), None)
    mouth = [row for f, row in points.items() if 7148 <= f <= 7160 and row["live"] and row["grounded"]
             and row["y"] == 128 and row["camera"] <= 1216]
    latch = next((row for f, row in points.items() if 7148 <= f <= 7163 and row["engine"] == 3), None)
    dates = (6986, 6987, 7019, 7044, 7056, 7148, 7152, 7155, 7156, 7157, 7158, 7159, 7160, 7163)
    return dict(first_lift=support, safe_top=max(mouth, key=lambda row: row["x16"], default=None), latch=latch,
                samples={f: points[f] for f in dates if f in points})


def run():
    lift.OUT = OUT / "phase"
    lift.OUT.mkdir(exist_ok=True, parents=True)
    common, _ = stairs.pinned(FAST_PIN, FAST, FIRST, 7004)
    reports = {}
    for label, (movie, archive, last) in SOURCES.items():
        lift.LAST = last
        tip, source_sha = stairs.pinned(archive, movie, FIRST if label == "shore-phase" else 7148, last)
        source = stairs.movie_pads(movie)
        case = f"{label}-one-row"
        trial = stairs.edited_trial(case, {CHANGED: 65}, source)
        assert source[CHANGED - 1] == "R.....BA" and len(trial["edits"]) == 1
        native, proof = lift.replay(label, movie, FIRST, [trial], common | tip)
        expected, changed = native["baseline"], native[case]
        change(movie, lift.movie_for(label, case))
        baseline, candidate = summary(expected), summary(changed)
        bridge_control, bridge_changed = baseline["samples"][7044], candidate["samples"][7044]
        assert all(bridge_control[k] == bridge_changed[k] for k in ("x16", "raw", "camera", "y"))
        assert candidate["first_lift"]["frame"] == 6986 and baseline["first_lift"]["frame"] == 6987
        count = sum(a != b for a, b in zip(expected[7044], changed[7044], strict=True))
        reports[label] = dict(control=baseline, changed=candidate, pin_trace_sha256=source_sha,
                              native=proof, ram_bytes_changed_7044=count)
        if label == "shore-phase":
            reports[label]["pinned"] = pin(label, case, changed, "one-row-earlier-lift.fm2")
        elif (candidate["latch"] and candidate["latch"]["pointer"] == 47
              and candidate["latch"]["entrance"] == 0 and candidate["latch"]["frame"] <= 7160
              and candidate["samples"][7163]["pointer"] == 47):
            reports[label]["pinned"] = pin(label, case, changed, f"{label}.fm2")
        elif label == "boundary-phase" and candidate["latch"] and baseline["latch"]:
            if candidate["latch"]["x16"] > baseline["latch"]["x16"]:
                reports[label]["pinned"] = pin(label, case, changed, None)
    assert sum(v["native"]["counters"]["emulated_frames"] for v in reports.values()) <= 24_000
    return reports


if __name__ == "__main__":
    print(json.dumps(run(), indent=2, sort_keys=True))
