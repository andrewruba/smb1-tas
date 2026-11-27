#!/usr/bin/env python3
"""Test earlier Down from the faster grounded World 4-2 approach."""

import csv
import json
import subprocess
import sys

from scout import B, HERE, OUT, ROOM, ROOT, digest, spans

sys.path.insert(0, str(ROOT / "experiments/E121-four-two-opening-acceleration"))
from opening import RAW_MASKS, advance, input_class, mask, position, ram_state  # noqa: E402


MOVIE = HERE / "candidates/leading-approach.fm2"
MOVIE_SHA = "223b363be4c55106710ffeec2bab45afff6a33024615ebb2511b9e475b00011a"
BRANCH, LAST_DOWN, END = 7152, 7161, 7242
FIRST_MOUTH, LAST_MOUTH = 1348, 1356


def camera(ram):
    return 256 * ram[0x71A] + ram[0x71C]


def initial():
    folder = OUT / "fceux-leading-approach-001"
    report = json.loads((folder / "validation.json").read_text())
    runtime = json.loads((ROOT / "toolchain.json").read_text())
    trace = folder / "trace.csv"
    assert report["status"] == "complete" and digest(trace) == report["trace_sha256"]
    assert digest(MOVIE) == report["hashes"]["movie"] == MOVIE_SHA
    assert report["hashes"]["emulator"] == runtime["fceux"]["binary_sha256"]
    assert report["hashes"]["rom"] == runtime["baseline"]["rom_file_sha256"]
    with trace.open(newline="") as stream:
        ram = next(bytes.fromhex(row["ram_hex"]) for row in csv.DictReader(stream)
                   if int(row["frame"]) == BRANCH)
    fields = (0x0E, 0x1D, 0xCE, 0x490, 0x785, 0x723, 0x750, 0x751)
    assert tuple(ram[index] for index in fields) == (8, 0, 128, 255, 0, 0, 47, 0)
    assert (position(ram), camera(ram), ram[0x57], ram[0x705]) == (21358, 1202, 40, 24)
    return ram, report["trace_sha256"]


def model(ram, trace_sha, *, branch=BRANCH):
    assert ram[0x1D] == 0 or branch == 7150 and ram[0x1D] == 1
    classes = {ground: {(input_class(raw, ground, ground), bool(raw & 4 and not raw & 3)): raw
                        for raw in RAW_MASKS} for ground in (False, True)}
    nodes = {(ram_state(ram), position(ram), camera(ram)): b""}
    frames, witnesses, transitions = [], [], 0
    for frame in range(branch + 1, LAST_DOWN + 1):
        continuation, hits = {}, {}
        ground = frame != 7151
        for (state, xpos, camera_x), pads in nodes.items():
            for (args, down), raw in classes[ground].items():
                after = advance(state, args)
                moved = xpos + after[0]
                scroll = max(0, moved // 16 - xpos // 16)
                next_camera = camera_x + scroll
                transitions += 1
                if next_camera > 1216:
                    continue
                if down and FIRST_MOUTH <= moved // 16 <= LAST_MOUTH:
                    if scroll == 0:
                        hits.setdefault((after, moved, next_camera), pads + bytes((raw,)))
                    continue
                # A zero-scroll Down must already be at the mouth on the previous frame.
                if frame < LAST_DOWN and moved + 40 * (LAST_DOWN - 1 - frame) >= FIRST_MOUTH * 16:
                    continuation.setdefault((after, moved, next_camera), pads + bytes((raw,)))
        assert len(continuation) <= 150_000 and transitions <= 5_000_000, (frame, len(continuation), transitions)
        nodes = continuation
        frames.append(dict(frame=frame, states=len(nodes), zero_scroll_entries=len(hits)))
        for (state, xpos, camera_x), pads in sorted(hits.items(), key=lambda hit: (hit[0][1], hit[0][0]))[:24]:
            witnesses.append(dict(frame=frame, x=xpos / 16, camera=camera_x, raw_speed=state[0],
                                  force=state[1], pads=[mask(raw) for raw in pads]))
    return dict(source_trace_sha256=trace_sha, transitions=transitions, frames=frames, witnesses=witnesses)


def config(witnesses, *, branch=BRANCH):
    trials = []
    for index, witness in enumerate(witnesses):
        edits = dict(enumerate(witness["pads"], start=branch + 1))
        edits.update(dict.fromkeys(range(witness["frame"] + 1, 7166), B))
        trials.append(dict(id=f'entry-{witness["frame"]}-{index:02d}', edits=spans(edits)))
    latch = {**ROOM, "0x000e": 3, "0x0750": 47, "0x0751": 0, "0x06ff": 0}
    warp = {**ROOM, "0x074e": 1, "0x0750": 47, "0x0751": 0, "0x006d": 0, "0x0086": 24, "0x00ce": 176}
    gates = (("zero-scroll-latch", 7159, 7165, latch), ("warp-ready", 7234, END, warp))
    return dict(schema_version=2, branch_frame=branch, end_frame=END, trials=trials,
                milestones=[dict(id=name, kind="diagnostic", start_frame=first, end_frame=last, when=when)
                            for name, first, last, when in gates], references={}, continuations=[],
                trace_windows=[dict(start_frame=branch, end_frame=7211), dict(start_frame=7234, end_frame=7240)],
                limits=dict(max_episodes=len(trials) + 1,
                            max_emulated_frames=branch + (len(trials) + 2) * (END - branch)))


def main():
    result = model(*initial())
    with (OUT / "pipe-model.json").open("x") as stream:
        json.dump(result, stream, indent=2)
        stream.write("\n")
    print(result["transitions"], result["frames"], flush=True)
    if not result["witnesses"]:
        return
    path = OUT / "pipe.json"
    with path.open("x") as stream:
        json.dump(config(result["witnesses"]), stream, indent=2)
        stream.write("\n")
    subprocess.run([sys.executable, "scripts/try_inputs_v2.py", "--movie", str(MOVIE),
                    "--config", str(path), "--out", str(OUT / "pipe-001"), "--timeout", "180"],
                   cwd=ROOT, check=True)


if __name__ == "__main__":
    main()
