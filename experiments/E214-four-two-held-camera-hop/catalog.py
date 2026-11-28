#!/usr/bin/env python3
"""Check the held-camera screen and its selected original-start replay."""

import json

import hold


def main():
    screen = json.loads((hold.OUT / "screen.json").read_text())
    result = screen["result"]
    assert result["passing"] == 0 and result["selected"] == []
    selected = result["best_jump"]
    assert selected["jumped"] and selected["frame"] == 6963
    assert result["best"]["offset"] == selected["offset"] == 131.75

    folder = hold.OUT / "fceux-jump-001"
    path = folder / "trace.csv"
    replay = json.loads((folder / "validation.json").read_text())
    movie = hold.HERE / "candidates/fresh-floor-hop.fm2"
    toolchain = json.loads((hold.ROOT / "toolchain.json").read_text())
    assert replay["status"] == "complete"
    assert (replay["start_frame"], replay["end_frame"]) == (selected["branch"], hold.BRIDGE)
    assert replay["trace_sha256"] == hold.digest(path)
    assert replay["hashes"]["movie"] == hold.digest(movie)
    assert replay["hashes"]["emulator"] == toolchain["fceux"]["binary_sha256"]
    assert replay["hashes"]["rom"] == toolchain["baseline"]["rom_file_sha256"]
    _, lines, indices, _ = hold.h.read_movie(hold.ROOT / selected["parent"])
    edits = [dict(frame=frame, length=1, buttons=hold.contact.fm2_pad(raw))
             for frame, raw in enumerate(selected["masks"], selected["branch"] + 1)]
    assert movie.read_bytes() == hold.h.edited_movie(lines, indices, dict(edits=edits))

    ram = {int(row["frame"]): bytes.fromhex(row["ram_hex"]) for row in hold.rows(path)}
    matched = 0
    for frame, raw in enumerate(selected["masks"], selected["branch"] + 1):
        before, after = ram[frame - 1], ram[frame]
        state = hold.contact.physics.extract(before), hold.camera(before), before[0x785]
        observed = hold.contact.physics.extract(after), hold.camera(after), after[0x785]
        assert after[0x6FC] == raw
        assert hold.advance(state, raw, frame == hold.ground_after(selected["branch"])) == observed
        matched += 1

    points = []
    for frame in (6948, 6959, 6962, 6963, 6964, hold.BRIDGE):
        sample = ram[frame]
        pose, camera = hold.contact.physics.extract(sample), hold.camera(sample)
        assert sample[0x0E] == 8
        points.append(dict(frame=frame, x=pose.x16 / 16, y=sample[0xCE], raw_speed=pose.speed,
                           player_state=pose.state, camera=camera, side_timer=sample[0x785],
                           integer_separation=pose.x16 // 16 - camera))
    assert points[3]["x"] == selected["x"] and points[3]["side_timer"] == 1
    assert points[3]["player_state"] == 1 and points[3]["integer_separation"] == 131
    assert points[-1]["x"] == 905.25 and points[-1]["raw_speed"] == 24
    print(json.dumps(dict(
        roots=screen["roots"], validated_observed_updates=screen["validated"],
        archived_pose_rows=screen["archives"], modeled_updates=result["updates"],
        terminal_branches=result["terminal"], passing=result["passing"],
        best_ground=result["best"], best_jump=selected,
        replay_trace_sha256=replay["trace_sha256"], replay_hashes=replay["hashes"],
        replay_matched_updates=matched, replay_points=points,
        x_deficit_on_6982=911.625 - points[-1]["x"],
    ), indent=2))


if __name__ == "__main__":
    main()
