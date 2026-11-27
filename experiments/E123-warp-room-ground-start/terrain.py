#!/usr/bin/env python3
"""Try earlier terrain jumps after clearing the first warp-room gap."""

from itertools import product
import json
import subprocess
import sys

from scout import MOVIE, MOVIE_SHA, OUT, RB, ROOM, ROOT, file_digest, spans


BRANCH, FIRST_TERRAIN, END = 7268, 7301, 7940


def config(parent):
    distinct = {}
    handoffs = (7326, 7597, 7714)
    policies = [(release, earlier, handoff, RB) for release, earlier, handoff in
                product(range(7271, 7276), range(5), handoffs)]
    policies.extend((7274, 2, handoff, "........") for handoff in handoffs)
    for release, earlier, handoff, coast in policies:
        launch = FIRST_TERRAIN - earlier
        pads = [parent[frame - 1] for frame in range(BRANCH + 1, release)]
        pads.extend([coast] * (launch - release))
        pads.extend(parent[frame + earlier - 1] for frame in range(launch, handoff + 1))
        pads.extend(parent[handoff:7714])
        trial = f"release{release}-early{earlier}-through{handoff}"
        if coast != RB:
            trial += "-neutral"
        distinct.setdefault(tuple(pads), trial)
    trials = [dict(id=trial, edits=spans(pads, start=BRANCH + 1)) for pads, trial in distinct.items()]
    assert len(trials) == 68
    warp = {**ROOM, "0x075f": 7, "0x075c": 0, "0x0750": 48}
    gates = (("far-side-floor", 7294, 7300, {**ROOM, "0x00ce": 176, "0x001d": 0, "0x0057": 40}),
             ("first-high-floor", 7312, 7326, {**ROOM, "0x00ce": 112, "0x001d": 0, "0x0057": 40}),
             ("warp-active", 7585, 7605, {**ROOM, "0x06d6": 6}),
             ("world-eight-latch", 7707, 7718, {**warp, "0x000e": 3}),
             ("eight-one-ready", 7908, END, warp))
    return dict(schema_version=2, branch_frame=BRANCH, end_frame=END, trials=trials,
                milestones=[dict(id=name, kind="diagnostic", start_frame=first, end_frame=last, when=when)
                            for name, first, last, when in gates], references={}, continuations=[],
                trace_windows=[dict(start_frame=a, end_frame=b) for a, b in
                               ((7294, 7303), (7316, 7321), (7594, 7599), (7708, 7712), (7911, 7913), (7932, 7934))],
                limits=dict(max_episodes=len(trials) + 1,
                            max_emulated_frames=BRANCH + (len(trials) + 2) * (END - BRANCH)))


def main():
    with MOVIE.open("rb") as stream:
        assert file_digest(stream, "sha256").hexdigest() == MOVIE_SHA
    parent = [line.split("|")[2] for line in MOVIE.read_text().splitlines() if line.startswith("|")]
    job = config(parent)
    path = OUT / "terrain.json"
    with path.open("x") as stream:
        json.dump(job, stream, indent=2)
        stream.write("\n")
    subprocess.run([sys.executable, "scripts/try_inputs_v2.py", "--movie", str(MOVIE), "--config", str(path),
                    "--out", str(OUT / "terrain-001"), "--timeout", "180"], cwd=ROOT, check=True)


if __name__ == "__main__":
    main()
