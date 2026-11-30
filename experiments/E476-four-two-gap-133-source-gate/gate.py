#!/usr/bin/env python3
"""Measure the source pace of the pinned stock NES gap-133 shore."""

import json
from pathlib import Path
import sys


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
LOCAL = ROOT / "local/experiments"
E474 = HERE.parent / "E474-four-two-walking-crest-force"
E468 = HERE.parent / "E468-four-two-gap-132-shore-source"
sys.path.insert(0, str(HERE.parent / "E320-four-two-fast-release-source"))
import carry


SHORE_MOVIE = E474 / "candidates/gap-133-shore.fm2"
MOUTH, CAP, CAMERA_MAX, DEADLINE, CHECKPOINT = 1348 * 16, 40, 1216, 7160, 7152
E441_GATE = 21_386


def point(frame, ram):
    return carry.pose(frame, ram) | {
        "x16": carry.x16(ram),
        "vine": ram[0x398] != 0 and ram[0x14] != 0 and ram[0x1B] == 47,
        "source_plant": any(ram[0x0F + slot] and ram[0x16 + slot] == 13
                            and 256 * ram[0x6E + slot] + ram[0x87 + slot] == 1352 for slot in range(6)),
    }


def bounds(frame, x):
    latest_pre_down = x + CAP * (DEADLINE - 1 - frame)
    latest_foot = latest_pre_down + CAP
    return dict(frame=frame, x16=x, projected_x16_at_7152=x + CAP * (CHECKPOINT - frame),
                e441_7152_shortfall_x16=E441_GATE - (x + CAP * (CHECKPOINT - frame)),
                latest_zero_scroll_start_x16=latest_pre_down,
                zero_scroll_shortfall_x16=MOUTH - latest_pre_down, latest_foot_x16=latest_foot,
                foot_shortfall_x16=MOUTH - latest_foot,
                earliest_cap_mouth=frame + (MOUTH - x + CAP - 1) // CAP)


def compare_shore():
    local = LOCAL / "E474"
    latest = local / "late-recover-shore.fm2"
    sha = carry.digest(SHORE_MOVIE)
    assert sha == carry.digest(latest) == "c1ca0bbb378dde00a2856b63f35b7d4ebc95b6a47a883fcd5ba97d5087ea7d7e"
    traces, digest = carry.pin_samples(SHORE_MOVIE, local / "fceux-late-recover-shore")
    assert digest == "2c6255fae5f3e8f650e6b9942860fb9ed181e53fd8cbadcffc1bee8a1c4f6cdb"
    assert list(traces) == list(range(6910, 7055))
    landmarks = {6948: 13015, 6982: 14292, 7024: 15972, 7044: 16772, 7054: 17172}
    for frame, x in landmarks.items():
        ram = traces[frame]
        assert carry.x16(ram) == x and x // 16 - carry.camera(ram) == 133
        assert carry.live(ram) and ram[0x750:0x752] == bytes((47, 0))
    assert all(traces[f][0x57] == 40 for f in range(6982, 7055))
    assert all(carry.x16(traces[f]) - carry.x16(traces[f - 1]) == CAP for f in range(6983, 7055))
    floor = next(f for f in range(7004, 7055) if traces[f][0x1D] == 0 and traces[f][0xCE] in (176, 192))
    assert floor == 7024
    assert all(carry.x16(traces[f]) - carry.x16(traces[f - 1]) <= CAP for f in range(6949, 7055))
    assert not any(point(f, ram)["vine"] for f, ram in traces.items())
    return traces, digest, sha


def source_plates(traces):
    donors = {
        "E447": ("E447-four-two-vine-source-composition/candidates/vine-source-approach.fm2",
                 "E447/fceux-combination", (7061, 29), (7100, 18)),
        "E460": ("E460-four-two-early-tall-pipe-descent/candidates/early-tall-pipe-clearance.fm2",
                 "E460/fceux-7098-clearance", (7058, 30), (7098, 20)),
        "E468": ("E468-four-two-gap-132-shore-source/candidates/shallow-source-top.fm2",
                 "E468/fceux-near-7067-a30-tall-7108", (7067, 30), (7108, 20)),
    }
    anchor = carry.x16(traces[7054])

    def translated(rows, timing):
        frame, hold = timing
        x = carry.x16(rows[frame])
        steps = (x - anchor + CAP // 2) // CAP
        return dict(donor_frame=frame, donor_x16=x, hold=hold, proposed_frame=7054 + steps,
                    projected_x16=anchor + steps * CAP)

    plan = {}
    for name, (tape, folder, near, tall) in donors.items():
        rows, sha = carry.pin_samples(HERE.parent / tape, LOCAL / folder)
        for frame, _ in (near, tall):
            assert rows[frame][0x6FC] & 128 and rows[frame-1][0x1D] == 0
        plan[name] = dict(trace_sha256=sha, near=translated(rows, near), tall=translated(rows, tall))
        if name == "E468":
            proof = carry.load(E468 / "evidence.json")["cases"]["near-7067-a30-tall-7108"]
            assert sha == proof["trace_sha256"] and carry.digest(HERE.parent / tape) == proof["movie_sha256"]
            exhausted = point(DEADLINE, rows[DEADLINE])
            assert exhausted["x16"] == 21431 and exhausted["separation"] == 132
    lift_date = min(range(6994, 7024), key=lambda f: abs(carry.x16(traces[f]) - 972.75 * 16))
    before_vine = point(lift_date, traces[lift_date])
    assert lift_date == 7014 and before_vine["state"] == 1
    return plan, exhausted, before_vine


def report():
    toolchain = carry.load(ROOT / "toolchain.json")
    game = toolchain["game_disassembly"]
    src = ROOT / game["source_path"]
    for filename, expected in game["verification"]["source_files_sha256"].items():
        assert carry.digest(src / filename) == expected
    traces, digest, sha = compare_shore()
    plan, gap132, before_vine = source_plates(traces)
    checks = [bounds(f, carry.x16(traces[f])) for f in (6948, 6982, 7024, 7044, 7054)]
    assert all(row["foot_shortfall_x16"] > 0 for row in checks)
    latest = checks[-1]
    return dict(
        anchor=dict(movie=SHORE_MOVIE.relative_to(ROOT).as_posix(), movie_sha256=sha, trace_sha256=digest,
                    first_shore=point(7024, traces[7024]),
                    checkpoints=[point(f, traces[f]) for f in (6948, 6982, 7014, 7044, 7054)]),
        pace_bounds=checks,
        camera_columns={str(gap): [x for x in range(1348, 1357) if x - gap <= CAMERA_MAX] for gap in (132, 133)},
        necessary_7063_x16_with_instant_cap=dict(before_foot=MOUTH - CAP * (DEADLINE - 7063),
                                                 before_zero_scroll=MOUTH - CAP * (DEADLINE - 1 - 7063)),
        gap132_measured=gap132, gap133_cap_difference_x16=latest["latest_foot_x16"] - gap132["x16"],
        translated_near_and_tall=plan, nearest_donor_lift_x=before_vine, source_replay_qualified=False,
    )


if __name__ == "__main__":
    print(json.dumps(report(), indent=2))
