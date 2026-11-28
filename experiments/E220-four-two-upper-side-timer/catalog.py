#!/usr/bin/env python3
"""Check the first-brick model result and original-start witness."""

import json

from side import BRIDGE, OUT, ROOT, START, hold, state, step, witness


def main():
    path = OUT / "screen.json"
    result = json.loads(path.read_text())
    screen = result["screen"]
    assert screen["held_132"] == screen["joint_bound"] == 0
    best = screen["best"]
    movie = ROOT / "experiments/E220-four-two-upper-side-timer/candidates/refined-first-strip-hold.fm2"
    assert movie.read_bytes() == witness(result)

    folder = OUT / "fceux-refined-hold-001"
    trace = folder / "trace.csv"
    replay = json.loads((folder / "validation.json").read_text())
    tools = json.loads((ROOT / "toolchain.json").read_text())
    assert replay["status"] == "complete" and replay["trace_sha256"] == hold.digest(trace)
    assert replay["hashes"]["movie"] == hold.digest(movie)
    assert replay["hashes"]["emulator"] == tools["fceux"]["binary_sha256"]
    assert replay["hashes"]["rom"] == tools["baseline"]["rom_file_sha256"]
    saved = {int(row["frame"]): bytes.fromhex(row["ram_hex"]) for row in hold.rows(trace)}
    assert set(saved) == set(range(START, BRIDGE + 1))
    for frame, raw in enumerate(best["masks"], START + 1):
        assert saved[frame][0x6FC] == raw
        assert step(state(saved[frame - 1]), raw, frame) == state(saved[frame]), frame

    points = []
    for frame in (START, 6922, 6923, 6934, 6938, 6939, BRIDGE):
        ram = saved[frame]
        x16 = hold.contact.physics.extract(ram).x16
        camera = hold.camera(ram)
        points.append(dict(frame=frame, x=x16 / 16, y=ram[0xCE], raw_speed=ram[0x57],
                           camera=camera, timer=ram[0x785], separation=x16 // 16 - camera))
    assert (points[4]["frame"], points[4]["x"], points[4]["camera"], points[4]["timer"]) == (
        6938, 812.6875, 681, 1
    )
    assert points[4]["x"] == best["x"] and points[-1]["separation"] == 131
    print(json.dumps(dict(archive_matches=result["matches"], roots=result["roots"],
                          screen_sha256=hold.digest(path), search=screen,
                          matched_new_updates=len(best["masks"]), replay_sha256=hold.digest(trace),
                          replay_hashes=replay["hashes"], observations=points), indent=2))


if __name__ == "__main__":
    main()
