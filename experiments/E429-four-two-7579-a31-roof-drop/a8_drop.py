#!/usr/bin/env python3
"""Pin one stock A8 roof reland and compare its frame-7579 A31 jump."""

import importlib.util
from pathlib import Path


HERE = Path(__file__).resolve().parent
EXPERIMENTS = HERE.parent
LOCAL = HERE.parents[1] / "local/experiments"
OUT = LOCAL / "E429"
SOURCE = EXPERIMENTS / "E402-four-two-left-facing-zero-roof/candidates/left-facing-zero-roof.fm2"
FIRST, LAND, SECOND, GATE = 7546, 7578, 7579, 7634
EXPECTED = (40, 100, 40, 2, 1, True, 0)

spec = importlib.util.spec_from_file_location(
    "earlier_drop_cells", EXPERIMENTS / "E427-four-two-7577-left-second-drop/brake_relay.py")
relay = importlib.util.module_from_spec(spec)
spec.loader.exec_module(relay)
stairs, floor, jump = relay.stairs, relay.floor, relay.jump
stairs.OUT = floor.OUT = relay.OUT = OUT
relay.LAND, relay.SECOND = LAND, SECOND
relay.CELLS = {31: (GATE, 2004, 20)}
relay.a6.SOURCE, relay.a6.LAND, relay.a6.GATE = SOURCE, LAND, GATE
relay.a6.earlier.LAND = LAND


def observe():
    source = SOURCE.parents[1]
    archive = floor.load(source / "evidence.json")["observation"]
    base, base_sha = stairs.pinned(LOCAL / "E402/fceux-left-b-001", SOURCE, FIRST, FIRST)
    assert floor.digest(SOURCE) == archive["changed_movie_sha256"] and base_sha == archive["changed_trace_sha256"]
    terrain = stairs.setup_terrain()
    assert terrain == archive["terrain_sha256"]
    root = stairs.pose(base[FIRST])
    assert (root.x / 16, root.y, root.state, root.fraction) == (757.0625, 32, 0, 56)
    assert root.motion == (40, 164, 40, 2, 1, True, 0) and not root.previous_a
    assert all(stairs.wall.solid(x, 64) and not stairs.wall.solid(x, 56) for x in range(768, 849, 16))
    age, arc = jump.arc(jump.CLASSES[0], 8)
    assert (age, arc[age - 1][0], arc[age - 1][3]) == (LAND - FIRST, 35, 48)

    inputs = {date: 193 if date <= 7554 else 65 if date <= 7570 else 64
              for date in range(FIRST + 1, LAND + 1)}
    trial = stairs.edited_trial("left-a8-coast", inputs, stairs.movie_pads(SOURCE))
    native = stairs.run_native("hop", SOURCE, FIRST, LAND, [trial], 8_000)[trial["id"]]
    movie = floor.movie_for("hop", trial["id"])
    edited = relay.a6.verify_edits(movie, inputs)
    pinned, trace_sha = floor.pin(movie, "fceux-hop-001", FIRST, LAND)
    assert pinned == native and pinned[FIRST] == base[FIRST]
    assert all(pinned[date][0x6FC] == raw for date, raw in inputs.items())
    floor.compare_control(pinned)
    measured = {date: stairs.pose(ram) for date, ram in pinned.items()}
    pose = measured[LAND]
    eligible = (
        (pose.x / 16, pose.y, pose.state, pose.fraction) == (837.0625, 32, 0, 48)
        and pose.motion == EXPECTED
        and all(measured[date].state for date in range(FIRST + 1, LAND))
        and all(state.x == root.x + (date - FIRST) * 40 and state.motion[0] == 40
                for date, state in measured.items())
    )
    counters = floor.load(OUT / "hop-001/run.json")["counters"]
    result = dict(source_movie_sha256=archive["changed_movie_sha256"], source_trace_sha256=base_sha,
                  terrain_sha256=terrain, movie_sha256=floor.digest(movie), trace_sha256=trace_sha,
                  matched_samples=len(pinned), changed_rows=edited, counters=counters, eligible=eligible,
                  poses={date: floor.describe(date, pinned[date]) for date in (FIRST, 7554, 7570, LAND)})
    floor.report(OUT / "observation.json", result)
    return result, pose


if __name__ == "__main__":
    relay.observe = observe
    relay.main()
