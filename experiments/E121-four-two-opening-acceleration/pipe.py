#!/usr/bin/env python3
"""Find ordinary grounded NES Down inputs from the changed 4-2 approach."""

import argparse
import csv
import json
import subprocess
import sys

from carry import ROOM, spans
from opening import HERE, OUT, RAW_MASKS, ROOT, advance, digest, input_class, mask, position, ram_state


PARENT = HERE / "candidates/leading-source-approach.fm2"
PARENT_SHA = "133b9f3f4de46eab4864561ca3bfbcd77d74f1ab7754c19fdcb250ea9b3fe58e"
BRANCH, LAST_DOWN, END = 7152, 7162, 7242
MODELED = OUT / "pipe-model.json"
FIRST_MOUTH, LAST_MOUTH = 1348, 1356


def camera(ram):
    return 256 * ram[0x71A] + ram[0x71C]


def initial():
    folder = OUT / "fceux-approach-001"
    report = json.loads((folder / "validation.json").read_text())
    trace = folder / "trace.csv"
    assert report["status"] == "complete" and digest(trace) == report["trace_sha256"]
    assert digest(PARENT) == report["hashes"]["movie"] == PARENT_SHA
    with trace.open(newline="") as stream:
        ram = next(bytes.fromhex(row["ram_hex"]) for row in csv.DictReader(stream) if int(row["frame"]) == BRANCH)
    fields = (0x0E, 0x1D, 0xCE, 0x490, 0x785, 0x723, 0x750, 0x751)
    assert tuple(ram[i] for i in fields) == (8, 0, 128, 255, 0, 0, 47, 0)
    assert (position(ram), camera(ram)) == (21314, 1200)
    return ram, report["trace_sha256"]


def model():
    ram, trace_sha = initial()
    classes = {(input_class(raw, True, True), bool(raw & 4 and not raw & 3)): raw for raw in RAW_MASKS}
    nodes = {(ram_state(ram), position(ram), camera(ram)): b""}
    frames, leaders, changes = [], [], 0
    for f in range(BRANCH + 1, LAST_DOWN + 1):
        continuation, hits = {}, {}
        for (state, x, scroll_x), pads in nodes.items():
            for (args, down), raw in classes.items():
                after = advance(state, args)
                moved = x + after[0]
                scrolling = max(0, moved // 16 - x // 16)
                next_camera = scroll_x + scrolling
                changes += 1
                if next_camera > 1216 or moved < 1332 * 16:
                    continue
                if down and FIRST_MOUTH <= moved // 16 <= LAST_MOUTH:
                    if scrolling == 0:
                        hits.setdefault((after, moved, next_camera), pads + bytes((raw,)))
                    continue
                if moved + 40 * (LAST_DOWN - f) >= FIRST_MOUTH * 16:
                    continuation.setdefault((after, moved, next_camera), pads + bytes((raw,)))
        assert len(continuation) <= 150_000 and changes <= 5_000_000, (f, len(continuation), changes)
        nodes = continuation
        frames.append(dict(frame=f, active_states=len(nodes), zero_scroll_entries=len(hits)))
        for (state, x, cam), pads in sorted(hits.items(), key=lambda row: (row[0][1], row[0][0]))[:24]:
            leaders.append(dict(frame=f, x=x / 16, camera=cam, raw_speed=state[0], force=state[1],
                                pads=[mask(raw) for raw in pads]))
    return dict(source_trace_sha256=trace_sha, transitions=changes, frames=frames, leaders=leaders[:48])


def config(leaders):
    trials = []
    for index, leader in enumerate(leaders):
        edits = dict(enumerate(leader["pads"], start=BRANCH + 1))
        edits.update(dict.fromkeys(range(leader["frame"] + 1, 7166), "......B."))
        trials.append(dict(id=f'd{leader["frame"]}-case{index:02d}', edits=spans(edits)))
    source = {**ROOM, "0x0750": 47, "0x0751": 0, "0x000e": 3}
    warp = {**source, "0x074e": 1, "0x000e": 8, "0x006d": 0, "0x0086": 24, "0x00ce": 176}
    profiles = (("zero-scroll-latch", 7159, 7165, {**source, "0x06ff": 0}),
                ("warp-ready", 7234, END, warp))
    return dict(schema_version=2, branch_frame=BRANCH, end_frame=END, trials=trials,
                milestones=[dict(id=name, kind="diagnostic", start_frame=lo, end_frame=hi, when=when)
                            for name, lo, hi, when in profiles], references={}, continuations=[],
                trace_windows=[dict(start_frame=7152, end_frame=7163), dict(start_frame=7234, end_frame=7240)],
                limits=dict(max_episodes=len(trials) + 1,
                            max_emulated_frames=BRANCH + (len(trials) + 2) * (END - BRANCH)))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--replay", action="store_true")
    args = parser.parse_args()
    result = model()
    if not args.replay:
        print(json.dumps(result, indent=2))
        return
    assert result == json.loads(MODELED.read_text())
    if not result["leaders"]:
        print("No modeled entry reaches the replay gate.")
        return
    path = OUT / "pipe.json"
    with path.open("x") as stream:
        stream.write(json.dumps(config(result["leaders"]), indent=2) + "\n")
    subprocess.run([sys.executable, "scripts/try_inputs_v2.py", "--movie", str(PARENT), "--config", str(path),
                    "--out", str(OUT / "pipe-001"), "--timeout", "180"], cwd=ROOT, check=True)


if __name__ == "__main__":
    main()
