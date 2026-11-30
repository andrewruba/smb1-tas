#!/usr/bin/env python3
"""Replay the wide source and direct catwalk in the same stock NES input movie."""

import argparse
import json
import shutil

from wide_tall import HERE, EXP, OUT, START, carry, point, room, source


E598 = EXP / "E598-four-two-direct-catwalk-from-high-pipe"
E564 = EXP / "E564-four-two-early-low-pipe-launch"
FIRST, LAST, END = 7237, 7714, 7940
NAME = "wide-direct-catwalk"


def references():
    source_ref = carry.load(HERE / "evidence.json")["pinned"]
    recipient = HERE / source_ref["movie"]
    source_rows, source_sha = carry.pin_samples(recipient, OUT / source_ref["archive"])
    assert (carry.digest(recipient), source_sha) == (source_ref["movie_sha256"], source_ref["trace_sha256"])
    e598 = carry.load(E598 / "evidence.json")
    quoted = e598["physical"]["pinned"]
    donor = E598 / "candidates" / quoted["movie"]
    donor_rows, donor_sha = carry.pin_samples(donor, OUT.parent / "E598/fceux-direct-catwalk-minimal")
    assert (carry.digest(donor), donor_sha) == (quoted["sha256"], quoted["trace_sha256"])
    earlier = E564 / "candidates/early-low-pipe.fm2"
    earlier_rows, earlier_sha = carry.pin_samples(earlier, OUT.parent / "E564/fceux-early-low-pipe-offscreen")
    assert earlier_sha == e598["controls"]["e564_trace_sha256"]
    assert carry.fm2.read_movie(donor)[3][:7380] == carry.fm2.read_movie(earlier)[3][:7380]
    for rows in (source_rows, earlier_rows):
        assert not room.ready(rows[7235]) and room.grounded(rows[7236], 176)
        assert (carry.x16(rows[7236]), carry.camera(rows[7236])) == (384, 0)
    return recipient, source_rows, donor, donor_rows, dict(recipient=source_ref["movie_sha256"],
                                                           recipient_trace=source_sha,
                                                           donor=quoted["sha256"], donor_trace=donor_sha)


def compose(recipient, donor):
    _, lines, indices, original = carry.fm2.read_movie(recipient)
    _, _, _, from_catwalk = carry.fm2.read_movie(donor)
    pads = room.pads(donor)
    rows = [f for f in range(FIRST, LAST+1) if original[f-1][1] != from_catwalk[f-1][1]]
    edits = [dict(frame=f, length=1, buttons=pads[f]) for f in rows]
    tape = carry.fm2.edited_movie(lines, indices, {"edits": edits})
    path = OUT / f"{NAME}.fm2"
    if path.exists():
        assert path.read_bytes() == tape
    else:
        path.write_bytes(tape)
    after = carry.fm2.read_movie(path)[3]
    assert original[:FIRST-1] == after[:FIRST-1] and original[LAST:] == after[LAST:]
    assert all(o[0::2] == n[0::2] for o, n in zip(original, after))
    assert all(after[f-1][1] == from_catwalk[f-1][1] for f in range(FIRST, LAST+1))
    return path, rows


def run(play):
    recipient, original, donor, donor_rows, auth = references()
    movie, edits = compose(recipient, donor)
    source.OUT = OUT
    rows, proof = source.pin(movie, NAME, START, END, play)
    assert all(rows[f] == original[f] for f in range(START, FIRST))
    assert rows[7161][0x0e] == 3 and rows[7161][0x6ff] == 0 and carry.camera(rows[7161]) == 1215
    assert room.grounded(rows[7236], 176)
    assert all(rows[f][0x750:0x752] == bytes((47, 0)) for f in range(7161, FIRST))
    lock = next(f for f in range(FIRST, END+1) if room.ready(rows[f]) and rows[f][0x6d6] == 6)
    latch = next(f for f in range(FIRST, END+1) if room.world_eight(rows[f]))
    play_8_1 = next(f for f in range(FIRST, END+1) if room.eight_one(rows[f]))
    assert (lock, latch, play_8_1) == (7596, 7711, 7933)
    checkpoints = (7380, 7410, 7431, lock, 7659, 7710, latch, play_8_1)
    assert all(room.motion(rows[f]) == room.motion(donor_rows[f]) for f in checkpoints)
    room_rows = range(FIRST-1, END+1)
    assert all(room.motion(rows[f]) == room.motion(donor_rows[f]) for f in room_rows)
    assert (carry.x16(rows[7431]), rows[7431][0xce], rows[7431][0x1d]) == (7513, 32, 0)
    final = HERE / "candidates" / movie.name
    if play and not final.exists():
        shutil.copyfile(movie, final)
    assert carry.digest(final) == proof["movie_sha256"]
    return dict(parents=auth, movie=final.relative_to(HERE).as_posix(), copied_span=[FIRST, LAST],
                modified_rows=len(edits), exact_source_rows=FIRST-START,
                matching_donor_movement_rows=len(room_rows),
                exact_donor_room_rows=sum(rows[f] == donor_rows[f] for f in room_rows),
                source=7161, room=7236, catwalk=7431,
                warp_lock=lock, world_eight=latch, playable_8_1=play_8_1,
                source_pose=point(7161, rows[7161]), **proof)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--play", action="store_true")
    print(json.dumps(run(parser.parse_args().play), indent=2))
